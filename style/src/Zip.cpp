#include "Zip.h"

#include <QFile>

#include <zlib.h>

#include <cstring>

namespace Aqua {

static quint16 u16(const QByteArray &b, qsizetype at)
{
    return quint16(quint8(b[at])) | quint16(quint8(b[at + 1])) << 8;
}

static quint32 u32(const QByteArray &b, qsizetype at)
{
    return quint32(u16(b, at)) | quint32(u16(b, at + 2)) << 16;
}

static void append16(QByteArray &b, quint16 v)
{
    b.append(char(v & 0xff));
    b.append(char(v >> 8));
}

static void append32(QByteArray &b, quint32 v)
{
    append16(b, quint16(v & 0xffff));
    append16(b, quint16(v >> 16));
}

ZipReader::ZipReader(const QString &path)
{
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly))
        return;
    m_data = file.readAll();

    // The end-of-central-directory record is the last 22 bytes, or sits before a comment of up to 65535 bytes.
    const qsizetype size = m_data.size();
    qsizetype end = -1;
    for (qsizetype at = size - 22; at >= 0 && at >= size - 22 - 65535; --at) {
        if (u32(m_data, at) == 0x06054b50) {
            end = at;
            break;
        }
    }
    if (end < 0)
        return;
    const quint16 count = u16(m_data, end + 10);
    qsizetype at = u32(m_data, end + 16);
    for (quint16 i = 0; i < count; ++i) {
        if (at + 46 > size || u32(m_data, at) != 0x02014b50)
            return;
        Entry entry;
        entry.method = u16(m_data, at + 10);
        entry.compressedSize = u32(m_data, at + 20);
        entry.size = u32(m_data, at + 24);
        entry.headerOffset = u32(m_data, at + 42);
        const quint16 nameLength = u16(m_data, at + 28), extraLength = u16(m_data, at + 30), commentLength = u16(m_data, at + 32);
        if (at + 46 + nameLength > size)
            return;
        m_entries.insert(QString::fromUtf8(m_data.mid(at + 46, nameLength)), entry);
        at += 46 + nameLength + extraLength + commentLength;
    }
    m_readable = true;
}

QByteArray ZipReader::fileData(const QString &name) const
{
    const auto it = m_entries.constFind(name);
    if (it == m_entries.constEnd())
        return {};
    const Entry &entry = *it;
    const qsizetype header = entry.headerOffset;
    if (header + 30 > m_data.size() || u32(m_data, header) != 0x04034b50)
        return {};
    const qsizetype start = header + 30 + u16(m_data, header + 26) + u16(m_data, header + 28);
    if (start + qsizetype(entry.compressedSize) > m_data.size())
        return {};
    if (entry.method == 0)
        return m_data.mid(start, entry.size);
    if (entry.method != 8)
        return {};

    QByteArray out(qsizetype(entry.size), Qt::Uninitialized);
    z_stream stream;
    std::memset(&stream, 0, sizeof stream);
    // Negative window bits: the zip format holds raw deflate data, without zlib's header.
    if (inflateInit2(&stream, -MAX_WBITS) != Z_OK)
        return {};
    stream.next_in = reinterpret_cast<Bytef *>(const_cast<char *>(m_data.constData() + start));
    stream.avail_in = entry.compressedSize;
    stream.next_out = reinterpret_cast<Bytef *>(out.data());
    stream.avail_out = entry.size;
    const int result = inflate(&stream, Z_FINISH);
    inflateEnd(&stream);
    return result == Z_STREAM_END && stream.total_out == entry.size ? out : QByteArray();
}

void ZipWriter::put(const QByteArray &bytes)
{
    if (m_device->write(bytes) != bytes.size())
        m_ok = false;
    m_written += quint32(bytes.size());
}

void ZipWriter::addFile(const QString &name, const QByteArray &data)
{
    Entry entry;
    entry.name = name.toUtf8();
    entry.size = quint32(data.size());
    entry.crc = quint32(crc32(0, reinterpret_cast<const Bytef *>(data.constData()), uInt(data.size())));
    entry.headerOffset = m_written;

    QByteArray packed = data;
    entry.method = 0;
    if (!data.isEmpty()) {
        z_stream stream;
        std::memset(&stream, 0, sizeof stream);
        if (deflateInit2(&stream, Z_DEFAULT_COMPRESSION, Z_DEFLATED, -MAX_WBITS, 8, Z_DEFAULT_STRATEGY) == Z_OK) {
            QByteArray out(qsizetype(deflateBound(&stream, uLong(data.size()))), Qt::Uninitialized);
            stream.next_in = reinterpret_cast<Bytef *>(const_cast<char *>(data.constData()));
            stream.avail_in = uInt(data.size());
            stream.next_out = reinterpret_cast<Bytef *>(out.data());
            stream.avail_out = uInt(out.size());
            if (deflate(&stream, Z_FINISH) == Z_STREAM_END && qsizetype(stream.total_out) < data.size()) {
                out.truncate(qsizetype(stream.total_out));
                packed = out;
                entry.method = 8;
            }
            deflateEnd(&stream);
        }
    }
    entry.compressedSize = quint32(packed.size());

    QByteArray header;
    append32(header, 0x04034b50);
    append16(header, 20);                 // version needed
    append16(header, 0x0800);             // names are UTF-8
    append16(header, entry.method);
    append16(header, 0);                  // time and date: the 1980 epoch
    append16(header, 0x21);
    append32(header, entry.crc);
    append32(header, entry.compressedSize);
    append32(header, entry.size);
    append16(header, quint16(entry.name.size()));
    append16(header, 0);                  // no extra field
    put(header);
    put(entry.name);
    put(packed);
    m_entries.append(entry);
}

void ZipWriter::close()
{
    const quint32 directoryStart = m_written;
    for (const Entry &entry : std::as_const(m_entries)) {
        QByteArray record;
        append32(record, 0x02014b50);
        append16(record, 20);
        append16(record, 20);
        append16(record, 0x0800);
        append16(record, entry.method);
        append16(record, 0);
        append16(record, 0x21);
        append32(record, entry.crc);
        append32(record, entry.compressedSize);
        append32(record, entry.size);
        append16(record, quint16(entry.name.size()));
        append16(record, 0);              // extra field
        append16(record, 0);              // comment
        append16(record, 0);              // disk number
        append16(record, 0);              // internal attributes
        append32(record, 0);              // external attributes
        append32(record, entry.headerOffset);
        put(record);
        put(entry.name);
    }
    QByteArray end;
    append32(end, 0x06054b50);
    append16(end, 0);
    append16(end, 0);
    append16(end, quint16(m_entries.size()));
    append16(end, quint16(m_entries.size()));
    append32(end, m_written - directoryStart);
    append32(end, directoryStart);
    append16(end, 0);
    put(end);
}

}
