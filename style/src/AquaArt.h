#pragma once

#include "AquaWidgets.h"

#include <QColor>
#include <QIcon>
#include <QImage>
#include <QPixmap>
#include <QString>

namespace Aqua {
QIcon artIcon(const QString &name);
QImage artImage(const QString &name);
// The file of the picture, NAME.png or (twice) NAME@2x.png, in the theme's images/apps/APP/; "" if there is none.
QString artFile(const QString &name, bool twice);
// The picture as a pixmap of the density it was drawn at (2 for NAME@2x.png); null if the theme has none.
QPixmap artPixmap(const QString &name);
// A strip of paper torn off along its bottom edge, HEIGHT points tall, which tiles
// sideways: Mountain Lion's torn-off pages, drawn here for a theme without them.
QPixmap drawnTornEdge(const QColor &paper, int height);
Segmented::Glyph artGlyph(const QString &name, const Segmented::Glyph &fallback);
QIcon artTemplateIcon(const QString &name, const QColor &color, bool engraved = true);
}
