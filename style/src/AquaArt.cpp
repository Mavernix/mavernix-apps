#include "AquaArt.h"
#include "AquaTheme.h"
#include "ThemeFolder.h"

#include <QPainter>
#include <QPolygonF>
#include <QRandomGenerator>
#include <QPixmap>

#include <algorithm>

namespace Aqua {
static QImage load(const QString &file)
{
    QImage image(file);  // an empty name loads nothing
    if (image.isNull())
        return image;
    image.setDevicePixelRatio(1);
    return image.convertToFormat(QImage::Format_ARGB32_Premultiplied);
}

// The picture the Theme Installer cut for this app, or "" if the theme has none.
static QString file(const QString &name, bool twice)
{
    return appPicture(Theme::appKey(), name + (twice ? QStringLiteral("@2x") : QString()) + QStringLiteral(".png"));
}

QString artFile(const QString &name, bool twice)
{
    return file(name, twice);
}

QImage artImage(const QString &name)
{
    const QImage big = load(file(name, true));
    return big.isNull() ? load(file(name, false)) : big;
}

QPixmap drawnTornEdge(const QColor &paper, int height)
{
    constexpr int width = 180;
    constexpr qreal dpr = 2;
    QImage image(QSize(width, height) * dpr, QImage::Format_ARGB32_Premultiplied);
    image.fill(Qt::transparent);
    image.setDevicePixelRatio(dpr);
    QPainter p(&image);
    p.setRenderHint(QPainter::Antialiasing);

    // The tear: a ragged line around the middle with now and then a deeper tongue
    // of paper. A fixed seed draws the same edge every time, and it ends where it
    // starts, so the strip tiles without a seam.
    QRandomGenerator random(0x7e4a);
    const qreal middle = height * 0.42;
    QPolygonF tear;
    tear << QPointF(0, 0);
    qreal first = middle;
    for (qreal x = 0; x < width - 2; x += 1.2 + random.generateDouble() * 2.6) {
        qreal y = middle + (random.generateDouble() - 0.5) * height * 0.42;
        if (random.bounded(8) == 0)
            y += height * (0.2 + random.generateDouble() * 0.25);
        y = std::clamp(y, 1.5, height - 1.5);
        if (x == 0)
            first = y;
        tear << QPointF(x, y);
    }
    tear << QPointF(width, first) << QPointF(width, 0);

    // Its shadow on the page below, then the paper.
    p.setPen(Qt::NoPen);
    p.setBrush(QColor(0, 0, 0, 55));
    p.drawPolygon(tear.translated(0, 1.6));
    p.setBrush(QColor(0, 0, 0, 45));
    p.drawPolygon(tear.translated(0, 0.7));
    QLinearGradient sheet(0, 0, 0, height);
    sheet.setColorAt(0, paper.darker(112));
    sheet.setColorAt(1, paper.darker(103));
    p.setBrush(sheet);
    p.drawPolygon(tear);

    // The torn fibres catch the light along the edge.
    p.setBrush(Qt::NoBrush);
    p.setPen(QPen(paper.lighter(106), 0.7));
    p.drawPolyline(tear.mid(1, tear.size() - 3));

    // The binding's shade at the top of the paper.
    p.setCompositionMode(QPainter::CompositionMode_SourceAtop);
    QLinearGradient shade(0, 0, 0, height * 0.55);
    shade.setColorAt(0, QColor(0, 0, 0, 70));
    shade.setColorAt(1, QColor(0, 0, 0, 0));
    p.fillRect(QRectF(0, 0, width, height), shade);
    p.end();
    return QPixmap::fromImage(image);
}

QPixmap artPixmap(const QString &name)
{
    const QImage big = load(file(name, true));
    if (!big.isNull()) {
        QPixmap pixmap = QPixmap::fromImage(big);
        pixmap.setDevicePixelRatio(2);
        return pixmap;
    }
    return QPixmap::fromImage(load(file(name, false)));
}

QIcon artIcon(const QString &name)
{
    QIcon icon;
    for (bool twice : {false, true}) {
        const QImage image = load(file(name, twice));
        if (!image.isNull())
            icon.addPixmap(QPixmap::fromImage(image));
    }
    return icon;
}

static QImage filled(const QImage &art, const QBrush &brush)
{
    QImage out = art;
    QPainter q(&out);
    q.setCompositionMode(QPainter::CompositionMode_SourceIn);
    q.fillRect(out.rect(), brush);
    return out;
}

Segmented::Glyph artGlyph(const QString &name, const Segmented::Glyph &fallback)
{
    const QImage big = load(file(name, true));
    const QImage art = big.isNull() ? load(file(name, false)) : big;
    if (art.isNull())
        return fallback;
    const qreal scale = big.isNull() ? 1 : 2;
    return [art, scale](QPainter &p, const QRectF &r, const QColor &c) {
        QSizeF size(art.width() / scale, art.height() / scale);
        const qreal fit = std::min({1.0, (r.width() - 2) / size.width(), (r.height() - 2) / size.height()});
        size *= fit;
        const QRectF target(qRound(r.center().x() - size.width() / 2), qRound(r.center().y() - size.height() / 2),
                            size.width(), size.height());
        p.save();
        p.setRenderHint(QPainter::SmoothPixmapTransform);
        p.drawImage(target, filled(art, c));
        p.restore();
    };
}

QIcon artTemplateIcon(const QString &name, const QColor &color, bool engraved)
{
    QIcon icon;
    for (bool twice : {false, true}) {
        const QImage art = load(file(name, twice));
        if (art.isNull())
            continue;
        const int step = twice ? 2 : 1;
        for (bool selected : {false, true}) {
            QImage out(art.size(), QImage::Format_ARGB32_Premultiplied);
            out.fill(Qt::transparent);
            QPainter q(&out);
            if (engraved || selected)
                q.drawImage(QPoint(0, step), filled(art, selected ? QColor(0, 0, 0, 90) : QColor(255, 255, 255, 170)));
            q.drawImage(QPoint(0, 0), filled(art, selected ? QColor(Qt::white) : color));
            q.end();
            icon.addPixmap(QPixmap::fromImage(out), selected ? QIcon::Selected : QIcon::Normal);
        }
    }
    return icon;
}
}
