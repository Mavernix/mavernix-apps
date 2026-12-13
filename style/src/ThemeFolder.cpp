#include "ThemeFolder.h"

#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QJsonDocument>
#include <QJsonObject>

namespace Aqua {
QString themeFolder()
{
    // Read once: a theme change restarts the programs anyway.
    static const QString folder = [] {
        const QString settingsFile = qEnvironmentVariable("DESKTOP_SHELL_SETTINGS");
        if (settingsFile.isEmpty())
            return QString();
        QFile file(settingsFile);
        if (!file.open(QIODevice::ReadOnly))
            return QString();
        const QString path = QJsonDocument::fromJson(file.readAll()).object().value(QStringLiteral("theme_directory")).toString();
        return QDir(path).exists() ? path : QString();
    }();
    return folder;
}

static QString existing(const QString &relativePath)
{
    if (themeFolder().isEmpty())
        return {};
    const QString path = themeFolder() + QLatin1Char('/') + relativePath;
    return QFileInfo::exists(path) ? path : QString();
}

QString themePicture(const QString &relativePath)
{
    return existing(relativePath);
}

QString appPicture(const QString &app, const QString &name)
{
    return existing(QStringLiteral("images/apps/%1/%2").arg(app, name));
}
}
