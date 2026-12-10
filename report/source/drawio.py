"""Tiny helper that writes draw.io (.drawio) files: plain mxGraph XML that draw.io opens and edits."""

from xml.sax.saxutils import escape

FONT = "fontFamily=Helvetica;fontSize=12;"
BOX = "rounded=0;whiteSpace=wrap;html=1;" + FONT
ROUND = "rounded=1;whiteSpace=wrap;html=1;arcSize=12;" + FONT
CLASS = "rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacingLeft=6;spacingTop=2;overflow=fill;" + FONT
ACTOR = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;" + FONT
USECASE = "ellipse;whiteSpace=wrap;html=1;" + FONT
BOUNDARY = "rounded=0;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fillColor=none;dashed=0;" + FONT
DECISION = "rhombus;whiteSpace=wrap;html=1;" + FONT
START = "ellipse;html=1;fillColor=#000000;strokeColor=#000000;"
END = "ellipse;html=1;shape=endState;fillColor=#000000;strokeColor=#000000;"
LANE = "swimlane;html=1;startSize=28;horizontal=1;fillColor=#F5F5F5;fontStyle=1;" + FONT
NOTE = "shape=note;whiteSpace=wrap;html=1;size=12;align=left;spacingLeft=6;fillColor=#FFF9DB;" + FONT
COMPONENT = "shape=component;align=left;spacingLeft=36;whiteSpace=wrap;html=1;" + FONT
NODE = "shape=cube;size=12;whiteSpace=wrap;html=1;verticalAlign=top;align=left;spacingLeft=8;spacingTop=6;fontStyle=1;boundedLbl=1;" + FONT
ARTIFACT = "shape=note;size=10;whiteSpace=wrap;html=1;" + FONT
CYL = "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=12;" + FONT
LIFELINE = "shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;container=1;collapsible=0;recursiveResize=0;outlineConnect=0;size=44;" + FONT
ACTIVATION = "html=1;points=[];perimeter=orthogonalPerimeter;fillColor=#FFFFFF;"

ARROW = "endArrow=block;endFill=1;html=1;rounded=0;" + FONT
OPEN = "endArrow=open;endFill=0;html=1;rounded=0;" + FONT
DASHED = "endArrow=open;endFill=0;dashed=1;html=1;rounded=0;" + FONT
LINE = "endArrow=none;html=1;rounded=0;" + FONT
ORTHO = "edgeStyle=orthogonalEdgeStyle;"
COMPOSE = "endArrow=none;startArrow=diamondThin;startFill=1;startSize=14;html=1;rounded=0;" + FONT
ASSOC = "endArrow=none;html=1;rounded=0;" + FONT
REPLY = "endArrow=open;endFill=0;dashed=1;html=1;rounded=0;" + FONT
MSG = "endArrow=block;endFill=1;html=1;rounded=0;" + FONT

# Colours (soft fills, readable in print)
BLUE = "fillColor=#DAE8FC;strokeColor=#6C8EBF;"
GREEN = "fillColor=#D5E8D4;strokeColor=#82B366;"
ORANGE = "fillColor=#FFE6CC;strokeColor=#D79B00;"
YELLOW = "fillColor=#FFF2CC;strokeColor=#D6B656;"
PURPLE = "fillColor=#E1D5E7;strokeColor=#9673A6;"
RED = "fillColor=#F8CECC;strokeColor=#B85450;"
GREY = "fillColor=#F5F5F5;strokeColor=#666666;"
WHITE = "fillColor=#FFFFFF;strokeColor=#333333;"


class Diagram:
    def __init__(self, name: str, width: int, height: int):
        self.name, self.width, self.height = name, width, height
        self.cells: list[str] = []
        self.n = 0

    def _id(self, given=None):
        self.n += 1
        return given or f"c{self.n}"

    def box(self, x, y, w, h, label="", style=BOX, id=None, parent="1"):
        cid = self._id(id)
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        return cid

    def edge(self, src, tgt, label="", style=ARROW, points=(), id=None, exit=None, entry=None):
        cid = self._id(id)
        if exit:
            style += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            style += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        pts = "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points)
        pts = f'<Array as="points">{pts}</Array>' if points else ""
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{style}" edge="1" parent="1" source="{src}" target="{tgt}">'
            f'<mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>'
        )
        return cid

    def line(self, x1, y1, x2, y2, label="", style=MSG, id=None):
        """An edge between two points (used for sequence-diagram messages)."""
        cid = self._id(id)
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{style}" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/>'
            f'<mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>'
        )
        return cid

    def xml(self) -> str:
        body = "".join(self.cells)
        return (
            f'<mxfile host="drawio"><diagram name="{escape(self.name)}" id="{self.name.replace(" ", "_")}">'
            f'<mxGraphModel dx="{self.width}" dy="{self.height}" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="0" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>'
        )

    def model_xml(self) -> str:
        """Only the <mxGraphModel> (what the draw.io viewer embeds)."""
        x = self.xml()
        return x[x.index("<mxGraphModel"): x.index("</diagram>")]


def cls(name, attrs=(), ops=(), stereo=""):
    """HTML label for a UML class box."""
    head = (f"<div style='text-align:center'>&laquo;{stereo}&raquo;<br><b>{name}</b></div>" if stereo
            else f"<div style='text-align:center'><b>{name}</b></div>")
    a = "<br>".join(attrs) if attrs else "&nbsp;"
    o = "<br>".join(ops) if ops else "&nbsp;"
    return f"{head}<hr size='1'>{a}<hr size='1'>{o}"


def table(name, rows):
    """HTML label for an ER table."""
    lines = "<br>".join(rows)
    return f"<div style='text-align:center'><b>{name}</b></div><hr size='1'>{lines}"
