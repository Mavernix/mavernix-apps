#pragma once

#include <QByteArray>
#include <QHash>
#include <QIODevice>
#include <QString>
#include <QVector>

// Reads and writes .zip files (Word and OpenDocument files are zip files).
// Qt has these classes only in its private headers, which tie a program to
// the exact Qt it was built with; this is the small part the apps need,
// built on zlib, which every system has.
namespace Aqua {

class ZipReader
{
public:
    explicit ZipReader(const QString &path);
    bool isReadable() const { return m_readable; }
    // The file's contents; empty if the archive has no such file.
    QByteArray fileData(const QString &name) const;

private:
    struct Entry {
        quint16 method = 0;
        quint32 compressedSize = 0;
        quint32 size = 0;
        quint32 headerOffset = 0;
    };
    QByteArray m_data;
    QHash<QString, Entry> m_entries;
    bool m_readable = false;
};

class ZipWriter
{
public:
    // Writes to `device`, which must stay open until close().
    explicit ZipWriter(QIODevice *device) : m_device(device) {}
    void addFile(const QString &name, const QByteArray &data);
    void close();
    bool ok() const { return m_ok; }

private:
    struct Entry {
        QByteArray name;
        quint32 crc = 0;
        quint32 compressedSize = 0;
        quint32 size = 0;
        quint32 headerOffset = 0;
        quint16 method = 0;
    };
    void put(const QByteArray &bytes);
    QIODevice *m_device;
    QVector<Entry> m_entries;
    quint32 m_written = 0;
    bool m_ok = true;
};

}
