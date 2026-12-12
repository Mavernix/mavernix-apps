// Zip files the apps write must open in other programs, and the ones other
// programs write must open here. Python's zipfile is the other program.
#include "Zip.h"

#include <QCoreApplication>
#include <QProcess>
#include <QTemporaryDir>
#include <QFile>

#include <cstdio>

static int failures = 0;

static void check(bool ok, const char *what)
{
    if (!ok) {
        std::fprintf(stderr, "FAIL: %s\n", what);
        ++failures;
    }
}

static QByteArray python(const QStringList &arguments)
{
    QProcess p;
    p.start(QStringLiteral("python3"), QStringList{QStringLiteral("-I"), QStringLiteral("-c")} + arguments);
    p.waitForFinished(20000);
    return p.readAllStandardOutput();
}

int main(int argc, char **argv)
{
    QCoreApplication app(argc, argv);
    QTemporaryDir dir;
    const QString ours = dir.filePath(QStringLiteral("ours.zip"));
    const QByteArray big = QByteArray("The quick brown fox. ").repeated(5000);
    const QByteArray tiny = "x";

    {
        QFile f(ours);
        check(f.open(QIODevice::WriteOnly), "open ours.zip");
        Aqua::ZipWriter z(&f);
        z.addFile(QStringLiteral("word/document.xml"), big);
        z.addFile(QStringLiteral("tiny.txt"), tiny);
        z.addFile(QStringLiteral("empty.txt"), QByteArray());
        z.addFile(QStringLiteral("ünï/čode.txt"), QByteArrayLiteral("utf8"));
        z.close();
        check(z.ok(), "writer reports ok");
    }

    // Our reader reads our writer.
    Aqua::ZipReader reader(ours);
    check(reader.isReadable(), "reader opens ours.zip");
    check(reader.fileData(QStringLiteral("word/document.xml")) == big, "big file roundtrip");
    check(reader.fileData(QStringLiteral("tiny.txt")) == tiny, "tiny file roundtrip");
    check(reader.fileData(QStringLiteral("empty.txt")).isEmpty(), "empty file");
    check(reader.fileData(QStringLiteral("ünï/čode.txt")) == "utf8", "UTF-8 name");
    check(reader.fileData(QStringLiteral("missing")).isEmpty(), "missing file is empty");

    // Python reads our writer.
    const QByteArray listing = python({QStringLiteral(
        "import zipfile,sys;z=zipfile.ZipFile(sys.argv[1]);assert z.testzip() is None;"
        "print(len(z.read('word/document.xml')),len(z.namelist()))"), ours});
    check(listing.trimmed() == QByteArray::number(big.size()) + " 4", "python reads our zip");

    // We read Python's: stored and deflated.
    const QString theirs = dir.filePath(QStringLiteral("theirs.zip"));
    python({QStringLiteral(
        "import zipfile,sys;z=zipfile.ZipFile(sys.argv[1],'w');"
        "z.writestr('a.txt','hello '*1000,zipfile.ZIP_DEFLATED);z.writestr('b.txt','plain',zipfile.ZIP_STORED);z.close()"),
        theirs});
    Aqua::ZipReader other(theirs);
    check(other.isReadable(), "reader opens python's zip");
    check(other.fileData(QStringLiteral("a.txt")) == QByteArray("hello ").repeated(1000), "deflated file from python");
    check(other.fileData(QStringLiteral("b.txt")) == "plain", "stored file from python");

    check(!Aqua::ZipReader(dir.filePath(QStringLiteral("nope.zip"))).isReadable(), "missing archive is unreadable");
    QFile junk(dir.filePath(QStringLiteral("junk.zip")));
    check(junk.open(QIODevice::WriteOnly), "open junk.zip");
    junk.write("not a zip file at all");
    junk.close();
    check(!Aqua::ZipReader(junk.fileName()).isReadable(), "junk is unreadable");

    return failures == 0 ? 0 : 1;
}
