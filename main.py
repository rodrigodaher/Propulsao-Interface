"""Protótipo visual do Simulador Didático de Propulsão de Aeronaves."""

from __future__ import annotations

import sys
from collections.abc import Sequence

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont, QPalette, QResizeEvent, QWheelEvent
from PySide6.QtWidgets import (
    QAbstractScrollArea,
    QApplication,
    QComboBox as QtComboBox,
    QDoubleSpinBox as QtDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpacerItem,
    QSpinBox as QtSpinBox,
    QStackedWidget,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


def forward_wheel_to_scroll_area(widget: QWidget, event: QWheelEvent) -> None:
    """Move the nearest scroll-area bars without modifying the hovered field."""
    ancestor = widget.parentWidget()
    while ancestor is not None and not isinstance(ancestor, QAbstractScrollArea):
        ancestor = ancestor.parentWidget()

    if not isinstance(ancestor, QAbstractScrollArea):
        event.ignore()
        return

    pixel_delta = event.pixelDelta()
    angle_delta = event.angleDelta()
    vertical_bar = ancestor.verticalScrollBar()
    horizontal_bar = ancestor.horizontalScrollBar()

    if not pixel_delta.isNull():
        vertical_bar.setValue(vertical_bar.value() - pixel_delta.y())
        horizontal_bar.setValue(horizontal_bar.value() - pixel_delta.x())
    else:
        vertical_steps = angle_delta.y() / 120.0
        horizontal_steps = angle_delta.x() / 120.0
        vertical_bar.setValue(
            vertical_bar.value() - round(vertical_steps * vertical_bar.singleStep() * 3)
        )
        horizontal_bar.setValue(
            horizontal_bar.value() - round(horizontal_steps * horizontal_bar.singleStep() * 3)
        )
    event.accept()


class WheelSafeComboBox(QtComboBox):
    """Combo box with a visible text arrow that never consumes page-wheel events."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._drop_arrow = QLabel("▼", self)
        self._drop_arrow.setObjectName("comboArrow")
        self._drop_arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._drop_arrow.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Propagate the wheel event so the containing page keeps scrolling."""
        forward_wheel_to_scroll_area(self, event)

    def resizeEvent(self, event: QResizeEvent) -> None:
        """Keep the textual dropdown indicator aligned at the far right."""
        super().resizeEvent(event)
        self._drop_arrow.setGeometry(max(0, self.width() - 32), 1, 30, max(0, self.height() - 2))
        self._drop_arrow.raise_()


class WheelSafeDoubleSpinBox(QtDoubleSpinBox):
    """Double spin box that preserves its value while the page is wheel-scrolled."""

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Propagate wheel input without changing the numeric value."""
        forward_wheel_to_scroll_area(self, event)


class WheelSafeSpinBox(QtSpinBox):
    """Integer spin box prepared for wheel-safe use in future visual fields."""

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Propagate wheel input without changing the numeric value."""
        forward_wheel_to_scroll_area(self, event)


# Preserve the established widget names throughout the existing single-file architecture.
QComboBox = WheelSafeComboBox
QDoubleSpinBox = WheelSafeDoubleSpinBox
QSpinBox = WheelSafeSpinBox


APP_STYLE = """
QMainWindow, QWidget#appRoot, QStackedWidget#pageStack,
QWidget#scrollPageContent, QWidget#qt_scrollarea_viewport {
    background: #f8f9fa;
    color: #1f2937;
    font-family: "Segoe UI", "Arial", sans-serif;
    font-size: 13px;
}

QStackedWidget#pageStack > QWidget {
    background: #f8f9fa;
}

QFrame#sidebar {
    background: #ffffff;
    border: none;
    border-right: 1px solid #e5e7eb;
}

QLabel#brandTitle {
    color: #7a1512;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.4px;
}

QLabel#brandSubtitle {
    color: #9ca3af;
    font-size: 11px;
    letter-spacing: 1px;
}

QPushButton[sidebar="true"] {
    background: transparent;
    color: #4b5563;
    border: none;
    border-radius: 7px;
    padding: 12px 14px;
    text-align: left;
    font-size: 13px;
    font-weight: 600;
}

QPushButton[sidebar="true"]:hover {
    background: #fff1f0;
    color: #b42318;
}

QPushButton[sidebar="true"][active="true"] {
    background: #fee4e2;
    color: #7a1512;
    border-left: 3px solid #b42318;
}

QLabel#pageTitle {
    color: #1f2937;
    font-size: 27px;
    font-weight: 750;
}

QLabel#pageSubtitle {
    color: #6b7280;
    font-size: 14px;
}

QLabel#sectionTitle {
    background: #fff5f4;
    color: #7a1512;
    border-left: 3px solid #d92d20;
    border-radius: 4px;
    padding: 7px 9px;
    font-size: 17px;
    font-weight: 700;
}

QLabel#fieldLabel {
    background: transparent;
    color: #4b5563;
    font-size: 12px;
    font-weight: 650;
    padding: 1px 0;
}

QLabel#smallCaption {
    color: #6b7280;
    font-size: 11px;
}

QFrame[card="true"] {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
}

QFrame[group="true"] {
    background: #ffffff;
    border: 1px solid #f1cfcc;
    border-top: 2px solid #d92d20;
    border-radius: 10px;
}

QFrame[accentCard="true"] {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-top: 4px solid #b42318;
    border-radius: 10px;
}

QLabel#cardEyebrow {
    color: #b42318;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}

QLabel#cardTitle {
    color: #1f2937;
    font-size: 19px;
    font-weight: 750;
}

QLabel#cardBody {
    color: #6b7280;
    font-size: 13px;
}

QLabel#metricValue {
    color: #b42318;
    font-size: 23px;
    font-weight: 750;
}

QPushButton {
    background: #b42318;
    color: #ffffff;
    border: 1px solid #b42318;
    border-radius: 6px;
    padding: 9px 15px;
    font-weight: 650;
}

QPushButton:hover {
    background: #7a1512;
    border-color: #7a1512;
}

QPushButton:disabled {
    background: #d1d5db;
    color: #f9fafb;
    border-color: #d1d5db;
}

QPushButton[secondary="true"] {
    background: #ffffff;
    color: #9b1c15;
    border: 1px solid #e7aaa5;
}

QPushButton[secondary="true"]:hover {
    background: #fff1f0;
    border-color: #d92d20;
}

QPushButton[quiet="true"] {
    background: #fee4e2;
    color: #7a1512;
    border: 1px solid #f7c2be;
}

QPushButton[danger="true"] {
    background: #ffffff;
    color: #b42318;
    border: 1px solid #f0b8b3;
    padding: 6px 10px;
}

QPushButton[danger="true"]:hover {
    background: #fee4e2;
}

QLineEdit, QComboBox, QDoubleSpinBox {
    min-height: 34px;
    background: #ffffff;
    color: #374151;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 0 9px;
}

QComboBox {
    padding-left: 10px;
    padding-right: 38px;
}

QComboBox:hover {
    background: #fffafa;
    border-color: #e7aaa5;
}

QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #d92d20;
    background: #ffffff;
}

QLineEdit[calculated="true"] {
    background: #f3f4f6;
    color: #6b7280;
    border-color: #e5e7eb;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 31px;
    background: #fff5f4;
    border: none;
    border-left: 1px solid #f1cfcc;
    border-top-right-radius: 5px;
    border-bottom-right-radius: 5px;
}

QComboBox::drop-down:hover {
    background: #fee4e2;
}

QComboBox::down-arrow {
    image: none;
    width: 0;
    height: 0;
}

QLabel#comboArrow {
    background: transparent;
    color: #b42318;
    border: none;
    font-size: 10px;
    font-weight: 800;
}

QComboBox QAbstractItemView {
    background: #ffffff;
    color: #1f2937;
    border: 1px solid #e7aaa5;
    border-radius: 5px;
    outline: 0;
    padding: 4px;
    selection-background-color: #fee4e2;
    selection-color: #7a1512;
}

QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    border: none;
    width: 22px;
}

QTableWidget {
    background: #ffffff;
    alternate-background-color: #f9fafb;
    color: #374151;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    gridline-color: #eceff2;
    selection-background-color: #fee4e2;
    selection-color: #7a1512;
}

QHeaderView::section {
    background: #fff1f0;
    color: #7a1512;
    border: none;
    border-right: 1px solid #f3d0cd;
    border-bottom: 1px solid #e7aaa5;
    padding: 9px 7px;
    font-weight: 700;
}

QTableCornerButton::section {
    background: #fff1f0;
    border: 1px solid #f3d0cd;
}

QScrollArea {
    border: none;
    background: #f8f9fa;
}

QScrollArea > QWidget > QWidget {
    background: #f8f9fa;
}

QScrollBar:vertical {
    background: #f3f4f6;
    width: 11px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: #d3a09c;
    border-radius: 4px;
    min-height: 30px;
}

QStatusBar {
    background: #ffffff;
    color: #6b7280;
    border-top: 1px solid #e5e7eb;
    font-size: 12px;
}

QMenu, QToolTip {
    background: #ffffff;
    color: #1f2937;
    border: 1px solid #e7aaa5;
}

QMenu::item:selected {
    background: #fee4e2;
    color: #7a1512;
}

QFrame#chartPlaceholder {
    background: #fffafa;
    border: 1px dashed #d3a09c;
    border-radius: 9px;
}

QLabel#chartText {
    color: #7a1512;
    font-size: 14px;
    font-weight: 650;
}

QFrame#derivedPanel, QFrame#choicePanel {
    background: #fafafa;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
}

QLabel#unitBadge {
    background: #f3f4f6;
    color: #6b7280;
    border: 1px solid #e5e7eb;
    border-radius: 5px;
    padding: 7px 9px;
}

QLabel#noteText {
    background: #fff1f0;
    color: #7a1512;
    border: 1px solid #f4c7c3;
    border-radius: 6px;
    padding: 9px;
    font-size: 11px;
}
"""


def create_light_palette() -> QPalette:
    """Build an application palette that remains light even outside styled widgets."""
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#F8F9FA"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#1F2937"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#FFFFFF"))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#F8F9FA"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#1F2937"))
    palette.setColor(QPalette.ColorRole.Button, QColor("#FFFFFF"))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor("#1F2937"))
    palette.setColor(QPalette.ColorRole.Highlight, QColor("#FEE4E2"))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#7A1512"))
    palette.setColor(
        QPalette.ColorGroup.Disabled,
        QPalette.ColorRole.Text,
        QColor("#9CA3AF"),
    )
    return palette


def make_label(text: str, object_name: str = "") -> QLabel:
    """Create a word-wrapped label with an optional style object name."""
    label = QLabel(text)
    label.setWordWrap(True)
    if object_name:
        label.setObjectName(object_name)
    return label


def make_field_label(text: str, tooltip: str = "") -> QLabel:
    """Create a consistent visible label for an input or selector."""
    label = make_label(text, "fieldLabel")
    if tooltip:
        label.setToolTip(tooltip)
    return label


def make_button(
    text: str,
    *,
    secondary: bool = False,
    quiet: bool = False,
    minimum_width: int = 0,
) -> QPushButton:
    """Create a static visual button without signals or connected actions."""
    button = QPushButton(text)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    if secondary:
        button.setProperty("secondary", True)
    if quiet:
        button.setProperty("quiet", True)
    if minimum_width:
        button.setMinimumWidth(minimum_width)
    return button


def make_scroll_page(content: QWidget) -> QScrollArea:
    """Wrap page content in a responsive, borderless scroll area."""
    content.setObjectName("scrollPageContent")
    content.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    scroll_area = QScrollArea()
    scroll_area.setWidgetResizable(True)
    scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    viewport_palette = scroll_area.viewport().palette()
    viewport_palette.setColor(QPalette.ColorRole.Window, QColor("#F8F9FA"))
    viewport_palette.setColor(QPalette.ColorRole.Base, QColor("#F8F9FA"))
    scroll_area.viewport().setPalette(viewport_palette)
    scroll_area.viewport().setAutoFillBackground(True)
    scroll_area.setWidget(content)
    return scroll_area


def configure_table(
    headers: Sequence[str], rows: Sequence[Sequence[str]], minimum_height: int = 210
) -> QTableWidget:
    """Create a read-only presentation table filled with fictional data."""
    table = QTableWidget(len(rows), len(headers))
    table.setHorizontalHeaderLabels(list(headers))
    table.setAlternatingRowColors(True)
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
    table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(36)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.setMinimumHeight(minimum_height)
    for row_index, row_data in enumerate(rows):
        for column_index, value in enumerate(row_data):
            item = QTableWidgetItem(value)
            item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            table.setItem(row_index, column_index, item)
    return table


class PageHeader(QWidget):
    """Reusable title and subtitle area for application pages."""

    def __init__(self, title: str, subtitle: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        layout.addWidget(make_label(title, "pageTitle"))
        layout.addWidget(make_label(subtitle, "pageSubtitle"))


class SectionFrame(QFrame):
    """Reusable white section used by forms and explanatory content."""

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setProperty("group", True)
        self.content_layout = QVBoxLayout(self)
        self.content_layout.setContentsMargins(20, 18, 20, 20)
        self.content_layout.setSpacing(12)
        self.content_layout.addWidget(make_label(title, "sectionTitle"))
        if subtitle:
            self.content_layout.addWidget(make_label(subtitle, "smallCaption"))


class FeatureCard(QFrame):
    """Large home-page card describing a future analysis workflow."""

    def __init__(self, eyebrow: str, title: str, body: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("accentCard", True)
        self.setMinimumHeight(205)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        layout.addWidget(make_label(eyebrow.upper(), "cardEyebrow"))
        layout.addWidget(make_label(title, "cardTitle"))
        layout.addWidget(make_label(body, "cardBody"))
        layout.addStretch()
        action_button = make_button("Iniciar análise")
        action_button.setMaximumWidth(160)
        layout.addWidget(action_button)
        # TODO BACKEND INTEGRATION


class MetricCard(QFrame):
    """Compact card for fictional output metrics."""

    def __init__(self, title: str, value: str, note: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("card", True)
        self.setMinimumHeight(125)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(17, 15, 17, 15)
        layout.setSpacing(6)
        layout.addWidget(make_label(title, "smallCaption"))
        layout.addWidget(make_label(value, "metricValue"))
        layout.addWidget(make_label(note, "smallCaption"))


class FormGroup(SectionFrame):
    """Reusable visual input group with no data persistence or validation."""

    def __init__(
        self,
        title: str,
        fields: Sequence[tuple[str, str, str]],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(title, "Campos ilustrativos — sem processamento nesta etapa.", parent)
        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        form.setFormAlignment(Qt.AlignmentFlag.AlignTop)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(11)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)

        for label_text, field_type, example in fields:
            field = self._create_field(field_type, example)
            form.addRow(make_field_label(label_text), field)
        self.content_layout.addLayout(form)
        # TODO BACKEND INTEGRATION

    @staticmethod
    def _create_field(field_type: str, example: str) -> QWidget:
        """Create one illustrative input widget from a compact field description."""
        if field_type == "combo":
            combo = QComboBox()
            combo.addItems(example.split("|"))
            return combo
        if field_type == "spin":
            spin = QDoubleSpinBox()
            spin.setRange(-100000.0, 100000.0)
            spin.setDecimals(2)
            spin.setValue(float(example))
            spin.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.UpDownArrows)
            return spin
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(example)
        return line_edit


class HomePage(QWidget):
    """Static landing page of the simulator prototype."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(22)

        layout.addWidget(
            PageHeader(
                "Simulador Didático de Propulsão de Aeronaves",
                "Ferramenta para estudo, análise e comparação de motores aeronáuticos.",
            )
        )

        cards_layout = QGridLayout()
        cards_layout.setHorizontalSpacing(16)
        cards_layout.setVerticalSpacing(16)
        cards = (
            FeatureCard(
                "Motor a reação",
                "Turbofan",
                "Análise de ponto de projeto e fora de projeto.",
            ),
            FeatureCard(
                "Potência no eixo",
                "Turboélice",
                "Análise de desempenho e potência propulsiva.",
            ),
            FeatureCard(
                "Análise integrada",
                "Estudo Comparativo",
                "Compare configurações sob a mesma condição de voo.",
            ),
        )
        for index, card in enumerate(cards):
            cards_layout.addWidget(card, 0, index)
            cards_layout.setColumnStretch(index, 1)
        layout.addLayout(cards_layout)

        quick_actions = SectionFrame(
            "Ações rápidas",
            "Atalhos preparados para os fluxos que serão implementados futuramente.",
        )
        quick_layout = QGridLayout()
        quick_layout.setHorizontalSpacing(10)
        quick_layout.setVerticalSpacing(10)
        quick_labels = (
            "Carregar Exercício 1",
            "Carregar Exercício 2",
            "Nova simulação",
            "Abrir biblioteca de casos",
        )
        for index, text in enumerate(quick_labels):
            quick_layout.addWidget(make_button(text, secondary=True), index // 2, index % 2)
        quick_actions.content_layout.addLayout(quick_layout)
        layout.addWidget(quick_actions)
        # TODO FILE IMPORT/EXPORT
        # TODO BACKEND INTEGRATION

        layout.addWidget(make_label("Últimas simulações", "sectionTitle"))
        simulations_table = configure_table(
            (
                "Tipo de motor",
                "Caso",
                "Altitude",
                "Mach",
                "Empuxo/Potência",
                "TSFC",
                "Data",
            ),
            (
                ("Turbofan", "Cruzeiro didático", "10.500 m", "0,78", "82,4 kN", "16,8 g/kN·s", "Exemplo"),
                ("Turboélice", "Subida acadêmica", "4.200 m", "0,42", "2.180 kW", "—", "Exemplo"),
                ("Turbofan", "Decolagem base", "Nível do mar", "0,20", "118,0 kN", "21,2 g/kN·s", "Exemplo"),
            ),
            190,
        )
        layout.addWidget(simulations_table)

        model_section = SectionFrame("Modelo didático")
        model_section.content_layout.addWidget(
            make_label(
                "Esta ferramenta foi concebida para apoiar o estudo de motores aeronáuticos. "
                "Em etapas futuras, permitirá inserir parâmetros de operação e visualizar "
                "resultados de desempenho calculados pelo modelo de propulsão.",
                "cardBody",
            )
        )
        layout.addWidget(model_section)

        layout.addStretch()
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(make_scroll_page(content))


class TechnicalParameterGroup(SectionFrame):
    """Technical form group with units, tooltips and illustrative initial values."""

    def __init__(
        self,
        title: str,
        fields: Sequence[tuple[str, str, str, str, str]],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(title, parent=parent)
        form = QFormLayout()
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(10)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)

        for label_text, field_type, value, unit, tooltip in fields:
            label = make_field_label(label_text, tooltip)
            editor = self._create_editor(field_type, value)
            editor.setToolTip(tooltip)

            field_container = QWidget()
            field_layout = QHBoxLayout(field_container)
            field_layout.setContentsMargins(0, 0, 0, 0)
            field_layout.setSpacing(7)
            field_layout.addWidget(editor, 1)
            if unit:
                unit_label = make_label(unit, "unitBadge")
                unit_label.setToolTip(tooltip)
                field_layout.addWidget(unit_label)
            form.addRow(label, field_container)

        self.content_layout.addLayout(form)

    @staticmethod
    def _create_editor(field_type: str, value: str) -> QWidget:
        """Create an illustrative editor without domain validation or persistence."""
        if field_type == "combo":
            combo = QComboBox()
            combo.addItems(value.split("|"))
            return combo
        if field_type == "spin":
            spin = QDoubleSpinBox()
            spin.setRange(-100000.0, 100000.0)
            spin.setDecimals(3)
            spin.setValue(float(value))
            return spin
        line_edit = QLineEdit(value)
        return line_edit


class NewSimulationPage(QWidget):
    """Visual workflow for atmosphere and engine configuration."""

    status_message = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(20)
        layout.addWidget(
            PageHeader(
                "Nova Simulação",
                "Defina a atmosfera, selecione o motor e organize os parâmetros do caso didático.",
            )
        )
        layout.addWidget(self._build_atmosphere_section())
        layout.addWidget(self._build_engine_selector_section())
        layout.addWidget(self.engine_parameter_stack)
        layout.addWidget(self._build_actions_section())
        layout.addStretch()

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(make_scroll_page(content))

    def _build_atmosphere_section(self) -> SectionFrame:
        section = SectionFrame(
            "Atmosfera",
            "Selecione um modelo e informe apenas as condições de entrada do ponto de voo.",
        )
        form = QFormLayout()
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(11)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)

        self.atmosphere_model = QComboBox()
        self.atmosphere_model.addItems(("ISA Padrão", "ISA Delta T"))
        self.atmosphere_model.setToolTip("Seleciona o modelo atmosférico de referência.")
        form.addRow(
            make_field_label(
                "Tipo de atmosfera",
                "Seleciona o modelo atmosférico de referência.",
            ),
            self.atmosphere_model,
        )

        altitude_row = QWidget()
        altitude_layout = QHBoxLayout(altitude_row)
        altitude_layout.setContentsMargins(0, 0, 0, 0)
        altitude_layout.setSpacing(7)
        altitude = QDoubleSpinBox()
        altitude.setRange(-500.0, 30000.0)
        altitude.setDecimals(1)
        altitude.setValue(11000.0)
        altitude.setToolTip("Altitude geométrica do ponto de operação.")
        altitude_unit = QComboBox()
        altitude_unit.addItems(("metros", "pés"))
        altitude_unit.setToolTip("Unidade utilizada para a altitude.")
        altitude_layout.addWidget(altitude, 1)
        altitude_layout.addWidget(altitude_unit)
        form.addRow(
            make_field_label("Altitude", "Altitude geométrica do ponto de operação."),
            altitude_row,
        )

        self.delta_t_row = QWidget()
        delta_layout = QHBoxLayout(self.delta_t_row)
        delta_layout.setContentsMargins(0, 0, 0, 0)
        delta_layout.setSpacing(7)
        delta_t = QDoubleSpinBox()
        delta_t.setRange(-80.0, 80.0)
        delta_t.setDecimals(1)
        delta_t.setValue(10.0)
        delta_t.setToolTip("Desvio de temperatura em relação à atmosfera ISA.")
        delta_layout.addWidget(delta_t, 1)
        delta_layout.addWidget(make_label("°C", "unitBadge"))
        self.delta_t_label = make_field_label(
            "Delta T ISA",
            "Desvio de temperatura em relação à atmosfera ISA.",
        )
        form.addRow(self.delta_t_label, self.delta_t_row)

        self.flight_input_mode = QComboBox()
        self.flight_input_mode.addItems(("Inserir Mach", "Inserir velocidade"))
        self.flight_input_mode.setToolTip("Escolhe a grandeza usada para definir a velocidade do voo.")
        form.addRow(
            make_field_label(
                "Forma de informar a velocidade",
                "Escolhe a grandeza usada para definir a velocidade do voo.",
            ),
            self.flight_input_mode,
        )

        self.flight_value_stack = QStackedWidget()
        mach_page = QWidget()
        mach_layout = QHBoxLayout(mach_page)
        mach_layout.setContentsMargins(0, 0, 0, 0)
        mach = QDoubleSpinBox()
        mach.setRange(0.0, 8.0)
        mach.setDecimals(3)
        mach.setValue(0.78)
        mach.setToolTip("Número de Mach do ponto de voo.")
        mach_layout.addWidget(mach, 1)
        mach_layout.addWidget(make_label("Mach", "unitBadge"))
        self.flight_value_stack.addWidget(mach_page)

        speed_page = QWidget()
        speed_layout = QHBoxLayout(speed_page)
        speed_layout.setContentsMargins(0, 0, 0, 0)
        speed_layout.setSpacing(7)
        speed = QDoubleSpinBox()
        speed.setRange(0.0, 10000.0)
        speed.setDecimals(2)
        speed.setValue(250.0)
        speed.setToolTip("Velocidade informada na unidade selecionada.")
        speed_unit = QComboBox()
        speed_unit.addItems(("m/s", "km/h", "kt"))
        speed_unit.setToolTip("Unidade utilizada para a velocidade.")
        speed_layout.addWidget(speed, 1)
        speed_layout.addWidget(speed_unit)
        self.flight_value_stack.addWidget(speed_page)
        self.flight_value_label = make_field_label(
            "Mach de voo",
            "Valor de Mach ou velocidade usado para definir o ponto de voo.",
        )
        form.addRow(self.flight_value_label, self.flight_value_stack)
        section.content_layout.addLayout(form)

        derived = QFrame()
        derived.setObjectName("derivedPanel")
        derived_layout = QGridLayout(derived)
        derived_layout.setContentsMargins(14, 13, 14, 14)
        derived_layout.setHorizontalSpacing(12)
        derived_layout.setVerticalSpacing(9)
        derived_layout.addWidget(make_label("Valores atmosféricos derivados", "sectionTitle"), 0, 0, 1, 2)
        derived_values = (
            ("Temperatura estática calculada", "216,65 K"),
            ("Pressão estática calculada", "22,63 kPa"),
            ("Densidade calculada", "0,364 kg/m³"),
            ("Velocidade do som calculada", "295,1 m/s"),
            ("Velocidade verdadeira / Mach correspondente", "230,2 m/s  •  M 0,78"),
        )
        for index, (label_text, value) in enumerate(derived_values, start=1):
            derived_layout.addWidget(make_field_label(label_text), index, 0)
            output = QLineEdit(value)
            output.setReadOnly(True)
            output.setProperty("calculated", True)
            output.setToolTip("Valor fictício reservado ao futuro modelo atmosférico.")
            derived_layout.addWidget(output, index, 1)
        derived_layout.setColumnStretch(1, 1)
        section.content_layout.addWidget(derived)

        self.delta_t_row.setVisible(False)
        self.delta_t_label.setVisible(False)
        self.atmosphere_model.currentIndexChanged.connect(
            self._set_delta_t_visible
        )
        self.flight_input_mode.currentIndexChanged.connect(self._set_flight_input_mode)
        # TODO REAL SIMULATION LOGIC
        return section

    def _set_delta_t_visible(self, atmosphere_index: int) -> None:
        """Show the Delta T label and editor only for the ISA Delta T mode."""
        is_delta_t = atmosphere_index == 1
        self.delta_t_label.setVisible(is_delta_t)
        self.delta_t_row.setVisible(is_delta_t)

    def _set_flight_input_mode(self, mode_index: int) -> None:
        """Switch visual speed entry and keep its visible label explicit."""
        self.flight_value_stack.setCurrentIndex(mode_index)
        self.flight_value_label.setText(
            "Mach de voo" if mode_index == 0 else "Velocidade de voo"
        )

    def _build_engine_selector_section(self) -> SectionFrame:
        section = SectionFrame(
            "Tipo do motor",
            "A seleção altera somente os formulários apresentados nesta versão do protótipo.",
        )
        self.engine_selector = QComboBox()
        self.engine_selector.addItems(("Turbofan", "Turboélice", "Turbojato", "Ramjet"))
        self.engine_selector.setToolTip("Seleciona a arquitetura de propulsão a configurar.")
        section.content_layout.addWidget(
            make_field_label(
                "Tipo do motor",
                "Seleciona a arquitetura de propulsão a configurar.",
            )
        )
        section.content_layout.addWidget(self.engine_selector)

        self.engine_parameter_stack = QStackedWidget()
        self.engine_parameter_stack.addWidget(self._build_turbofan_panel())
        self.engine_parameter_stack.addWidget(self._build_turboprop_panel())
        self.engine_parameter_stack.addWidget(self._build_turbojet_panel())
        self.engine_parameter_stack.addWidget(self._build_ramjet_panel())
        self.engine_selector.currentIndexChanged.connect(self.engine_parameter_stack.setCurrentIndex)
        return section

    @staticmethod
    def _build_parameter_panel(
        title: str,
        groups: Sequence[tuple[str, Sequence[tuple[str, str, str, str, str]]]],
    ) -> SectionFrame:
        panel = SectionFrame(
            f"Parâmetros específicos — {title}",
            "Valores iniciais meramente ilustrativos e sem processamento físico.",
        )
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)
        for index, (group_title, fields) in enumerate(groups):
            grid.addWidget(TechnicalParameterGroup(group_title, fields), index, 0)
        grid.setColumnStretch(0, 1)
        panel.content_layout.addLayout(grid)
        return panel

    def _build_turbofan_panel(self) -> SectionFrame:
        groups = (
            (
                "Arquitetura",
                (
                    ("Tipo de fluxo", "combo", "Fluxos separados|Fluxos misturados", "", "Configuração de descarga dos fluxos quente e frio."),
                    ("Razão de bypass (B)", "spin", "5.6", "—", "Relação entre as vazões do fluxo secundário e do núcleo."),
                    ("Número de eixos", "combo", "Um eixo|Dois eixos", "", "Quantidade de conjuntos mecânicos concêntricos."),
                ),
            ),
            (
                "Fan e compressor",
                (
                    ("Razão de pressão do fan", "spin", "1.65", "—", "Razão de pressão total através do fan."),
                    ("Eficiência isentrópica do fan", "spin", "0.89", "—", "Eficiência isentrópica adotada para o fan."),
                    ("Razão de pressão total do compressor", "spin", "28.0", "—", "Razão total de pressão do conjunto compressor."),
                    ("Eficiência isentrópica do compressor", "spin", "0.88", "—", "Eficiência isentrópica adotada para o compressor."),
                ),
            ),
            (
                "Câmara de combustão",
                (
                    ("Temperatura máxima Tₜ₄", "spin", "1550", "K", "Temperatura total máxima na entrada da turbina."),
                    ("Eficiência de combustão", "spin", "0.99", "—", "Eficiência representativa da conversão energética."),
                    ("Perda de pressão na câmara", "spin", "4.0", "%", "Perda de pressão total através da câmara."),
                ),
            ),
            (
                "Turbinas e parte mecânica",
                (
                    ("Eficiência da turbina de alta", "spin", "0.91", "—", "Eficiência isentrópica da turbina de alta pressão."),
                    ("Eficiência da turbina de baixa", "spin", "0.92", "—", "Eficiência isentrópica da turbina de baixa pressão."),
                    ("Eficiência mecânica dos eixos", "spin", "0.99", "—", "Eficiência de transmissão mecânica entre os componentes."),
                ),
            ),
            (
                "Bocais",
                (
                    ("Eficiência do bocal quente", "spin", "0.96", "—", "Eficiência do bocal do fluxo quente."),
                    ("Eficiência do bocal frio", "spin", "0.97", "—", "Eficiência do bocal do fluxo frio."),
                    ("Tipo de bocal", "combo", "Convergente|Convergente-divergente", "", "Geometria representativa do bocal."),
                ),
            ),
            (
                "Condição de operação",
                (
                    ("Rotação relativa (N₁)", "spin", "100", "%", "Rotação relativa do primeiro conjunto de eixo."),
                    ("Rotação relativa (N₂)", "spin", "96", "%", "Rotação relativa do segundo eixo, quando aplicável."),
                ),
            ),
        )
        panel = self._build_parameter_panel("Turbofan", groups)
        derived = QFrame()
        derived.setObjectName("derivedPanel")
        derived_layout = QGridLayout(derived)
        derived_layout.setContentsMargins(14, 12, 14, 14)
        derived_layout.addWidget(make_label("Coeficientes derivados da razão de bypass", "sectionTitle"), 0, 0, 1, 2)
        for row, (label_text, value) in enumerate((("A", "0,848"), ("C", "0,152")), start=1):
            derived_layout.addWidget(make_field_label(f"Coeficiente {label_text} calculado"), row, 0)
            field = QLineEdit(value)
            field.setReadOnly(True)
            field.setProperty("calculated", True)
            field.setToolTip("Valor fictício; será calculado a partir de B no modelo real.")
            derived_layout.addWidget(field, row, 1)
        derived_layout.addWidget(
            make_label(
                "Os coeficientes A e C serão calculados a partir do valor de B do ponto de projeto.",
                "noteText",
            ),
            3,
            0,
            1,
            2,
        )
        panel.content_layout.addWidget(derived)
        # TODO BACKEND INTEGRATION
        return panel

    def _build_turboprop_panel(self) -> SectionFrame:
        groups = (
            ("Compressor", (("Razão de pressão do compressor", "spin", "14.2", "—", "Razão de pressão total do compressor."), ("Eficiência isentrópica do compressor", "spin", "0.87", "—", "Eficiência isentrópica do compressor."))),
            ("Câmara de combustão", (("Temperatura máxima Tₜ₄", "spin", "1380", "K", "Temperatura total na entrada da turbina."), ("Eficiência de combustão", "spin", "0.98", "—", "Eficiência representativa da combustão."), ("Perda de pressão", "spin", "4.5", "%", "Perda de pressão na câmara."))),
            ("Turbinas", (("Eficiência da turbina geradora de gás", "spin", "0.89", "—", "Eficiência da turbina do gerador de gás."), ("Eficiência da turbina de potência", "spin", "0.91", "—", "Eficiência da turbina livre de potência."), ("Eficiência mecânica", "spin", "0.98", "—", "Eficiência da transmissão mecânica interna."))),
            ("Hélice e transmissão", (("Diâmetro da hélice", "spin", "3.9", "m", "Diâmetro nominal da hélice."), ("Rotação da hélice", "spin", "1200", "rpm", "Rotação nominal da hélice."), ("Eficiência da hélice", "spin", "0.86", "—", "Eficiência propulsiva adotada para a hélice."), ("Eficiência da caixa de redução", "spin", "0.98", "—", "Eficiência mecânica da caixa redutora."), ("Relação de redução", "spin", "12.5", ":1", "Relação entre as rotações do eixo e da hélice."))),
            ("Condição de operação", (("Potência solicitada", "spin", "2180", "kW", "Potência requerida no eixo de saída."), ("Rotação relativa do eixo", "spin", "100", "%", "Rotação relativa do eixo principal."))),
        )
        panel = self._build_parameter_panel("Turboélice", groups)
        # TODO BACKEND INTEGRATION
        return panel

    def _build_turbojet_panel(self) -> SectionFrame:
        groups = (
            ("Entrada e compressor", (("Recuperação de pressão da tomada", "spin", "0.98", "—", "Recuperação de pressão total na entrada."), ("Razão de pressão do compressor", "spin", "12.0", "—", "Razão total de pressão do compressor."), ("Eficiência do compressor", "spin", "0.86", "—", "Eficiência isentrópica do compressor."))),
            ("Câmara de combustão", (("Temperatura máxima Tₜ₄", "spin", "1500", "K", "Temperatura total máxima na entrada da turbina."), ("Eficiência de combustão", "spin", "0.98", "—", "Eficiência representativa da combustão."), ("Perda de pressão", "spin", "5.0", "%", "Perda de pressão total na câmara."))),
            ("Turbina e bocal", (("Eficiência da turbina", "spin", "0.90", "—", "Eficiência isentrópica da turbina."), ("Eficiência mecânica", "spin", "0.99", "—", "Eficiência da ligação mecânica."), ("Tipo de bocal", "combo", "Convergente|Convergente-divergente", "", "Geometria representativa do bocal."), ("Eficiência do bocal", "spin", "0.96", "—", "Eficiência de expansão no bocal."))),
            ("Condição de operação", (("Rotação relativa", "spin", "100", "%", "Rotação relativa do conjunto rotativo."), ("Pós-combustor", "combo", "Desligado|Ligado", "", "Estado visual do sistema de pós-combustão."))),
        )
        panel = self._build_parameter_panel("Turbojato", groups)
        # TODO BACKEND INTEGRATION
        return panel

    def _build_ramjet_panel(self) -> SectionFrame:
        groups = (
            ("Difusor e entrada", (("Recuperação de pressão na tomada", "spin", "0.94", "—", "Recuperação de pressão total na tomada de ar."), ("Eficiência do difusor", "spin", "0.92", "—", "Eficiência representativa do processo de difusão."))),
            ("Câmara de combustão", (("Temperatura máxima Tₜ₄", "spin", "1800", "K", "Temperatura total máxima da combustão."), ("Eficiência de combustão", "spin", "0.97", "—", "Eficiência representativa da combustão."), ("Perda de pressão", "spin", "6.0", "%", "Perda de pressão total na câmara."))),
            ("Bocal", (("Tipo de bocal", "combo", "Convergente|Convergente-divergente", "", "Geometria representativa do bocal."), ("Eficiência do bocal", "spin", "0.95", "—", "Eficiência de expansão do bocal."))),
            ("Condição de operação", (("Mach de projeto", "spin", "2.5", "Mach", "Número de Mach nominal de projeto."), ("Razão combustível-ar de referência", "spin", "0.025", "—", "Valor visual de referência, sem cálculo nesta etapa."), ("Estado do motor", "combo", "Operação nominal|Operação reduzida", "", "Condição visual de operação selecionada."))),
        )
        panel = self._build_parameter_panel("Ramjet", groups)
        # TODO BACKEND INTEGRATION
        return panel

    def _build_actions_section(self) -> SectionFrame:
        section = SectionFrame(
            "Ações da simulação",
            "As ações abaixo demonstram o fluxo previsto, sem arquivos ou cálculos reais.",
        )

        import_panel = QFrame()
        import_panel.setObjectName("choicePanel")
        import_layout = QVBoxLayout(import_panel)
        import_layout.setContentsMargins(14, 12, 14, 14)
        import_layout.setSpacing(8)
        import_layout.addWidget(make_label("Importar condições", "sectionTitle"))
        import_layout.addWidget(
            make_label(
                "Carregue futuramente um arquivo JSON ou CSV contendo condições atmosféricas e parâmetros do motor.",
                "smallCaption",
            )
        )
        import_button = make_button("Importar caso predefinido", secondary=True)
        import_button.setMaximumWidth(230)
        import_button.clicked.connect(
            lambda: self.status_message.emit("Importação de casos disponível em versão futura.")
        )
        import_layout.addWidget(import_button)
        section.content_layout.addWidget(import_panel)
        # TODO FILE IMPORT/EXPORT

        button_bar = QHBoxLayout()
        button_bar.setSpacing(10)
        button_bar.addStretch()
        export_button = make_button("Exportar resultados", secondary=True)
        export_button.setEnabled(False)
        export_button.setToolTip("Disponível após a conclusão de uma simulação.")
        simulate_button = make_button("Simular", minimum_width=145)
        simulate_button.clicked.connect(
            lambda: self.status_message.emit(
                "Simulação indisponível nesta versão do protótipo."
            )
        )
        button_bar.addWidget(export_button)
        button_bar.addWidget(simulate_button)
        section.content_layout.addLayout(button_bar)
        # TODO FILE IMPORT/EXPORT
        # TODO REAL SIMULATION LOGIC
        return section


class EngineInputPage(QWidget):
    """Base page for static turbofan and turboprop input forms."""

    def __init__(
        self,
        title: str,
        subtitle: str,
        groups: Sequence[tuple[str, Sequence[tuple[str, str, str]]]],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(20)
        layout.addWidget(PageHeader(title, subtitle))

        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)
        for index, (group_title, fields) in enumerate(groups):
            grid.addWidget(FormGroup(group_title, fields), index // 2, index % 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        layout.addLayout(grid)

        button_bar = QHBoxLayout()
        button_bar.setSpacing(10)
        button_bar.addStretch()
        button_bar.addWidget(make_button("Carregar dados do exercício", secondary=True))
        button_bar.addWidget(make_button("Validar entradas", secondary=True))
        button_bar.addWidget(make_button("Simular", minimum_width=120))
        layout.addLayout(button_bar)
        layout.addStretch()

        # TODO BACKEND INTEGRATION

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(make_scroll_page(content))


class TurbofanPage(EngineInputPage):
    """Provisional static turbofan input page."""

    def __init__(self, parent: QWidget | None = None) -> None:
        groups: tuple[tuple[str, tuple[tuple[str, str, str], ...]], ...] = (
            (
                "Condição de voo",
                (
                    ("Altitude [m]", "spin", "10500"),
                    ("Número de Mach", "spin", "0.78"),
                    ("Atmosfera", "combo", "Padrão ISA|Dia quente|Dia frio"),
                ),
            ),
            (
                "Ponto de projeto",
                (
                    ("Regime", "combo", "Cruzeiro|Decolagem|Subida"),
                    ("Empuxo requerido", "line", "Ex.: 82,4 kN"),
                    ("Temperatura de entrada", "line", "Ex.: valor de referência"),
                ),
            ),
            (
                "Condição fora de projeto",
                (
                    ("Modo de análise", "combo", "Referência|Altitude variável|Mach variável"),
                    ("Rotação corrigida", "line", "Ex.: percentual nominal"),
                    ("Área de saída", "line", "Ex.: área ilustrativa"),
                ),
            ),
            (
                "Parâmetros do motor",
                (
                    ("Razão de bypass", "spin", "5.60"),
                    ("Razão de pressão", "spin", "28.00"),
                    ("Eficiência de referência", "line", "Ex.: valor adimensional"),
                ),
            ),
        )
        super().__init__(
            "Análise de Turbofan",
            "Estrutura visual para condições de projeto e fora de projeto.",
            groups,
            parent,
        )


class TurbopropPage(EngineInputPage):
    """Provisional static turboprop input page."""

    def __init__(self, parent: QWidget | None = None) -> None:
        groups: tuple[tuple[str, tuple[tuple[str, str, str], ...]], ...] = (
            (
                "Condição de voo",
                (
                    ("Altitude [m]", "spin", "4200"),
                    ("Número de Mach", "spin", "0.42"),
                    ("Atmosfera", "combo", "Padrão ISA|Dia quente|Dia frio"),
                ),
            ),
            (
                "Núcleo do motor",
                (
                    ("Razão de compressão", "spin", "14.20"),
                    ("Temperatura da turbina", "line", "Ex.: temperatura de referência"),
                    ("Vazão de ar", "line", "Ex.: vazão nominal"),
                ),
            ),
            (
                "Hélice e transmissão",
                (
                    ("Diâmetro da hélice", "line", "Ex.: 3,9 m"),
                    ("Número de pás", "combo", "4 pás|5 pás|6 pás"),
                    ("Relação de transmissão", "line", "Ex.: valor de referência"),
                ),
            ),
            (
                "Condição de operação",
                (
                    ("Fase de voo", "combo", "Decolagem|Subida|Cruzeiro"),
                    ("Rotação da hélice", "line", "Ex.: rpm nominal"),
                    ("Potência solicitada", "line", "Ex.: potência no eixo"),
                ),
            ),
        )
        super().__init__(
            "Análise de Turboélice",
            "Estrutura visual para desempenho, hélice e potência propulsiva.",
            groups,
            parent,
        )


class ResultsPage(QWidget):
    """Visual results page with selectable placeholder charts."""

    status_message = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(20)
        layout.addWidget(
            PageHeader(
                "Resultados",
                "Consulte a estrutura prevista para resultados importados ou gerados futuramente.",
            )
        )

        source_section = SectionFrame(
            "Fonte dos resultados",
            "Escolha uma fonte visual; nenhum resultado real será carregado nesta versão.",
        )
        source_buttons = QHBoxLayout()
        source_buttons.setSpacing(10)
        recent_button = make_button("Usar simulação mais recente")
        import_button = make_button("Importar arquivo de resultados", secondary=True)
        recent_button.clicked.connect(
            lambda: self.status_message.emit(
                "A simulação mais recente estará disponível em versão futura."
            )
        )
        import_button.clicked.connect(
            lambda: self.status_message.emit(
                "Importação de resultados disponível em versão futura."
            )
        )
        source_buttons.addWidget(recent_button)
        source_buttons.addWidget(import_button)
        source_buttons.addStretch()
        source_section.content_layout.addLayout(source_buttons)
        layout.addWidget(source_section)
        # TODO BACKEND INTEGRATION
        # TODO FILE IMPORT/EXPORT

        layout.addWidget(make_label("Resultados principais", "sectionTitle"))
        metrics = QGridLayout()
        metrics.setSpacing(12)
        metric_data = (
            ("Empuxo líquido", "82,4 kN", "Valor fictício"),
            ("Potência útil", "2.180 kW", "Valor fictício"),
            ("Vazão mássica de ar", "126,5 kg/s", "Valor fictício"),
            ("Vazão de combustível", "1,38 kg/s", "Valor fictício"),
            ("TSFC", "16,8 g/kN·s", "Valor fictício"),
            ("Eficiência global", "31,6 %", "Valor fictício"),
        )
        for index, (title, value, note) in enumerate(metric_data):
            metrics.addWidget(MetricCard(title, value, note), index // 3, index % 3)
        for column in range(3):
            metrics.setColumnStretch(column, 1)
        layout.addLayout(metrics)

        layout.addWidget(make_label("Tabela de dados por estação", "sectionTitle"))
        stations_table = configure_table(
            (
                "Estação",
                "Componente",
                "Temperatura total",
                "Pressão total",
                "Temperatura estática",
                "Pressão estática",
                "Vazão mássica",
            ),
            (
                ("0", "Voo livre", "246 K", "34,8 kPa", "218 K", "23,8 kPa", "126,5 kg/s"),
                ("2", "Entrada", "246 K", "34,1 kPa", "224 K", "25,4 kPa", "126,5 kg/s"),
                ("3", "Compressor", "612 K", "642 kPa", "564 K", "512 kPa", "126,5 kg/s"),
                ("4", "Câmara", "1.540 K", "611 kPa", "1.438 K", "474 kPa", "127,9 kg/s"),
                ("5", "Turbina", "875 K", "96 kPa", "801 K", "72 kPa", "127,9 kg/s"),
            ),
            245,
        )
        layout.addWidget(stations_table)

        layout.addWidget(make_label("Área de gráficos", "sectionTitle"))
        chart_frame = QFrame()
        chart_frame.setObjectName("chartPlaceholder")
        chart_frame.setMinimumHeight(310)
        chart_layout = QVBoxLayout(chart_frame)
        chart_layout.addStretch()
        self.chart_title = make_label("Gráfico selecionado: Empuxo × Mach", "chartText")
        self.chart_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chart_layout.addWidget(self.chart_title)
        chart_layout.addWidget(
            make_label("Visualização gráfica reservada para integração futura.", "smallCaption"),
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        chart_layout.addStretch()
        layout.addWidget(chart_frame)

        chart_selector_section = SectionFrame(
            "Tipo de gráfico",
            "A seleção altera somente o título da área reservada.",
        )
        chart_selector = QComboBox()
        chart_selector.addItems(
            (
                "Empuxo × Mach",
                "TSFC × Mach",
                "Empuxo × Altitude",
                "Potência × Velocidade",
                "Empuxo/Potência × Rotação",
                "Eficiência propulsiva × Mach",
                "Temperatura por estação",
                "Pressão por estação",
            )
        )
        chart_selector.currentTextChanged.connect(
            lambda text: self.chart_title.setText(f"Gráfico selecionado: {text}")
        )
        chart_selector_section.content_layout.addWidget(
            make_field_label(
                "Gráfico exibido",
                "Seleciona o título da visualização gráfica reservada.",
            )
        )
        chart_selector_section.content_layout.addWidget(chart_selector)
        layout.addWidget(chart_selector_section)
        layout.addStretch()

        # TODO BACKEND INTEGRATION

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(make_scroll_page(content))

    @staticmethod
    def _chart_placeholder(text: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("chartPlaceholder")
        frame.setMinimumHeight(190)
        layout = QVBoxLayout(frame)
        layout.addStretch()
        label = make_label(text, "chartText")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        layout.addWidget(make_label("Área reservada para visualização futura.", "smallCaption"), alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()
        return frame


class ComparisonVisualizationCard(QFrame):
    """One removable table or chart card in the comparison workspace."""

    def __init__(self, kind: str, ordinal: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("card", True)
        self.kind = kind
        self.setMinimumHeight(270 if kind == "table" else 365)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        header = QHBoxLayout()
        default_title = (
            f"Tabela comparativa {ordinal}" if kind == "table" else f"Gráfico comparativo {ordinal}"
        )
        title_editor = QLineEdit(default_title)
        title_editor.setToolTip("Título visual editável desta comparação.")
        title_editor.setMaximumWidth(430)
        header.addWidget(make_field_label("Título da visualização"))
        header.addWidget(title_editor, 1)
        header.addStretch()
        edit_button = make_button("Editar configuração", secondary=True)
        self.remove_button = make_button("Remover")
        self.remove_button.setProperty("danger", True)
        header.addWidget(edit_button)
        header.addWidget(self.remove_button)
        layout.addLayout(header)

        if kind == "table":
            layout.addWidget(
                configure_table(
                    ("Métrica", "Caso A", "Caso B", "Observação"),
                    (
                        ("Empuxo líquido", "82,4 kN", "74,1 kN", "Dados fictícios"),
                        ("TSFC", "16,8 g/kN·s", "18,2 g/kN·s", "Dados fictícios"),
                        ("Eficiência global", "31,6 %", "29,8 %", "Dados fictícios"),
                    ),
                    175,
                )
            )
        else:
            metric_selector = QComboBox()
            metric_selector.addItems(
                (
                    "Empuxo líquido",
                    "Potência útil",
                    "TSFC",
                    "Eficiência global",
                    "Temperatura por estação",
                )
            )
            metric_selector.setToolTip("Métrica visual que será comparada futuramente.")
            layout.addWidget(
                make_field_label(
                    "Métrica comparada",
                    "Seleciona a métrica visual do gráfico comparativo.",
                )
            )
            layout.addWidget(metric_selector)
            chart = QFrame()
            chart.setObjectName("chartPlaceholder")
            chart.setMinimumHeight(220)
            chart_layout = QVBoxLayout(chart)
            chart_layout.addStretch()
            chart_title = make_label("Gráfico comparativo: Empuxo líquido", "chartText")
            chart_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chart_layout.addWidget(chart_title)
            chart_layout.addWidget(
                make_label("Área reservada — sem dados ou curvas reais.", "smallCaption"),
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
            chart_layout.addStretch()
            metric_selector.currentTextChanged.connect(
                lambda text: chart_title.setText(f"Gráfico comparativo: {text}")
            )
            layout.addWidget(chart)

        # TODO BACKEND INTEGRATION


class ComparisonPage(QWidget):
    """Cumulative visual workspace for up to five comparison items."""

    status_message = Signal(str)
    MAX_VISUALIZATIONS = 5

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.visualization_cards: list[ComparisonVisualizationCard] = []
        self.table_counter = 0
        self.chart_counter = 0

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(20)
        layout.addWidget(
            PageHeader(
                "Comparação",
                "Importe resultados ou adicione blocos de visualização para comparar diferentes motores e condições de operação.",
            )
        )

        import_section = SectionFrame(
            "Importar resultados",
            "Adicione futuramente conjuntos externos de dados à área de comparação.",
        )
        import_button = make_button("Importar resultados", secondary=True)
        import_button.setMaximumWidth(210)
        import_button.clicked.connect(
            lambda: self.status_message.emit(
                "Importação de resultados disponível em versão futura."
            )
        )
        import_section.content_layout.addWidget(import_button)
        layout.addWidget(import_section)
        # TODO FILE IMPORT/EXPORT

        self.items_container = QWidget()
        self.items_layout = QVBoxLayout(self.items_container)
        self.items_layout.setContentsMargins(0, 0, 0, 0)
        self.items_layout.setSpacing(14)
        layout.addWidget(self.items_container)

        self.add_section = SectionFrame(
            "Adicionar visualização",
            "Crie até cinco tabelas ou gráficos ilustrativos e mantenha os itens anteriores.",
        )
        self.add_visualization_button = make_button("+  Adicionar visualização", minimum_width=220)
        self.add_visualization_button.setToolTip("Adicione uma tabela ou um gráfico comparativo.")
        self.add_visualization_button.clicked.connect(self._toggle_choice_panel)
        self.add_section.content_layout.addWidget(self.add_visualization_button)

        self.choice_panel = QFrame()
        self.choice_panel.setObjectName("choicePanel")
        choice_layout = QHBoxLayout(self.choice_panel)
        choice_layout.setContentsMargins(12, 12, 12, 12)
        choice_layout.setSpacing(10)
        add_table_button = make_button("Adicionar tabela", secondary=True)
        add_chart_button = make_button("Adicionar gráfico", secondary=True)
        add_table_button.clicked.connect(lambda: self._add_visualization("table"))
        add_chart_button.clicked.connect(lambda: self._add_visualization("chart"))
        choice_layout.addWidget(add_table_button)
        choice_layout.addWidget(add_chart_button)
        choice_layout.addStretch()
        self.choice_panel.setVisible(False)
        self.add_section.content_layout.addWidget(self.choice_panel)

        self.limit_label = make_label(
            "Limite máximo de 5 visualizações atingido.",
            "noteText",
        )
        self.limit_label.setVisible(False)
        self.add_section.content_layout.addWidget(self.limit_label)
        layout.addWidget(self.add_section)
        layout.addStretch()

        # TODO BACKEND INTEGRATION
        # TODO FILE IMPORT/EXPORT

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(make_scroll_page(content))

    def _toggle_choice_panel(self) -> None:
        """Show or hide the in-page visualization type selector."""
        self.choice_panel.setVisible(not self.choice_panel.isVisible())

    def _add_visualization(self, kind: str) -> None:
        """Add one fictional visual card while respecting the five-item limit."""
        if len(self.visualization_cards) >= self.MAX_VISUALIZATIONS:
            return
        if kind == "table":
            self.table_counter += 1
            ordinal = self.table_counter
        else:
            self.chart_counter += 1
            ordinal = self.chart_counter

        card = ComparisonVisualizationCard(kind, ordinal)
        card.remove_button.clicked.connect(
            lambda _checked=False, current_card=card: self._remove_visualization(current_card)
        )
        self.visualization_cards.append(card)
        self.items_layout.addWidget(card)
        self._update_items_container_height()
        self.items_layout.invalidate()
        self.items_container.adjustSize()
        self.items_container.updateGeometry()
        self.choice_panel.setVisible(False)
        self._update_limit_state()
        self.status_message.emit("Visualização comparativa adicionada ao protótipo.")

    def _remove_visualization(self, card: ComparisonVisualizationCard) -> None:
        """Remove only the selected visual card from the comparison workspace."""
        if card not in self.visualization_cards:
            return
        self.visualization_cards.remove(card)
        self.items_layout.removeWidget(card)
        card.deleteLater()
        self._update_items_container_height()
        self.items_layout.invalidate()
        self.items_container.adjustSize()
        self.items_container.updateGeometry()
        self._update_limit_state()
        self.status_message.emit("Visualização removida da comparação.")

    def _update_limit_state(self) -> None:
        """Reflect the maximum item count in the add controls."""
        limit_reached = len(self.visualization_cards) >= self.MAX_VISUALIZATIONS
        self.add_visualization_button.setEnabled(not limit_reached)
        self.limit_label.setVisible(limit_reached)
        self.add_visualization_button.setToolTip(
            "Limite máximo de 5 visualizações atingido."
            if limit_reached
            else "Adicione uma tabela ou um gráfico comparativo."
        )
        if limit_reached:
            self.choice_panel.setVisible(False)

    def _update_items_container_height(self) -> None:
        """Reserve the full cumulative height so the outer page scrolls instead of compressing cards."""
        card_height = sum(card.minimumHeight() for card in self.visualization_cards)
        spacing_height = max(0, len(self.visualization_cards) - 1) * self.items_layout.spacing()
        self.items_container.setMinimumHeight(card_height + spacing_height)


class CaseCard(QFrame):
    """Static library card for a fictional teaching case."""

    def __init__(
        self,
        title: str,
        category: str,
        description: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setProperty("card", True)
        self.setMinimumHeight(190)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 17, 18, 17)
        layout.setSpacing(8)
        layout.addWidget(make_label(category.upper(), "cardEyebrow"))
        layout.addWidget(make_label(title, "cardTitle"))
        layout.addWidget(make_label(description, "cardBody"))
        layout.addStretch()
        actions = QHBoxLayout()
        actions.setSpacing(8)
        actions.addWidget(make_button("Carregar"))
        actions.addWidget(make_button("Duplicar e editar", secondary=True))
        layout.addLayout(actions)
        # TODO BACKEND INTEGRATION


class CaseLibraryPage(QWidget):
    """Static library of fictional educational cases."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(20)
        layout.addWidget(
            PageHeader(
                "Biblioteca de Casos",
                "Exemplos visuais de exercícios e cenários que poderão ser carregados futuramente.",
            )
        )

        cards = QGridLayout()
        cards.setHorizontalSpacing(16)
        cards.setVerticalSpacing(16)
        card_data = (
            ("Exercício 1 — Turbofan", "Exercício guiado", "Ponto de projeto em condição de cruzeiro."),
            ("Exercício 2 — Turboélice", "Exercício guiado", "Potência propulsiva em uma condição de subida."),
            ("Caso de cruzeiro", "Caso acadêmico", "Configuração ilustrativa para voo de cruzeiro."),
            ("Caso de decolagem", "Caso acadêmico", "Cenário visual para análise em baixa altitude."),
            ("Estudo livre", "Modelo vazio", "Base para uma futura configuração personalizada."),
        )
        for index, data in enumerate(card_data):
            cards.addWidget(CaseCard(*data), index // 2, index % 2)
        cards.setColumnStretch(0, 1)
        cards.setColumnStretch(1, 1)
        layout.addLayout(cards)
        layout.addStretch()

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(make_scroll_page(content))


class HelpPage(QWidget):
    """Static help and project-context page."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(20)
        layout.addWidget(
            PageHeader(
                "Ajuda",
                "Referência visual provisória para o uso acadêmico do simulador.",
            )
        )

        sections = (
            (
                "Sobre o simulador",
                "Ferramenta didática para organizar o estudo de desempenho e arquitetura de sistemas de propulsão de aeronaves.",
            ),
            (
                "Tipos de motor disponíveis",
                "O protótipo contempla turbofan, turboélice, turbojato e ramjet, cada qual com seu conjunto visual de parâmetros.",
            ),
            (
                "Condições atmosféricas",
                "Os modos ISA Padrão e ISA Delta T representam as futuras entradas para altitude, temperatura e velocidade de voo.",
            ),
            (
                "Significado dos principais parâmetros",
                "Razões de pressão, eficiências, temperaturas totais e rotações descrevem visualmente os componentes e sua condição de operação.",
            ),
            (
                "Unidades",
                "As grandezas exibem suas unidades junto aos campos, priorizando o Sistema Internacional e alternativas usuais na aviação.",
            ),
            (
                "Hipóteses e limitações",
                "Os valores são fictícios; ainda não há modelo termodinâmico, cálculo de desempenho ou validade para decisões de engenharia.",
            ),
            (
                "Créditos do grupo",
                "Projeto acadêmico desenvolvido para apoiar o aprendizado colaborativo em propulsão aeronáutica.",
            ),
        )
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)
        for index, (title, body) in enumerate(sections):
            frame = SectionFrame(title)
            frame.content_layout.addWidget(make_label(body, "cardBody"))
            frame.setMinimumHeight(145)
            grid.addWidget(frame, index // 2, index % 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        layout.addLayout(grid)
        layout.addStretch()

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(make_scroll_page(content))


class Sidebar(QFrame):
    """Light navigation sidebar for the five main application pages."""

    navigation_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(235)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 25, 18, 20)
        layout.setSpacing(7)

        brand = make_label("Propulsão de\nAeronaves", "brandTitle")
        subtitle = make_label("SIMULADOR DIDÁTICO", "brandSubtitle")
        layout.addWidget(brand)
        layout.addWidget(subtitle)
        layout.addSpacing(25)

        navigation_items = (
            ("home", "Início"),
            ("new_simulation", "Nova Simulação"),
            ("results", "Resultados"),
            ("comparison", "Comparação"),
            ("help", "Ajuda"),
        )
        self.navigation_buttons: dict[str, QPushButton] = {}
        for index, (page_key, item_text) in enumerate(navigation_items):
            button = QPushButton(item_text)
            button.setProperty("sidebar", True)
            if index == 0:
                button.setProperty("active", True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(43)
            button.clicked.connect(
                lambda _checked=False, key=page_key: self.navigation_requested.emit(key)
            )
            self.navigation_buttons[page_key] = button
            layout.addWidget(button)

        layout.addStretch()
        footer = make_label("PROTÓTIPO VISUAL\nVersão 0.0.1", "brandSubtitle")
        layout.addWidget(footer)

    def set_active_page(self, page_key: str) -> None:
        """Update only the visual active state of sidebar navigation buttons."""
        for key, button in self.navigation_buttons.items():
            button.setProperty("active", key == page_key)
            button.style().unpolish(button)
            button.style().polish(button)
            button.update()


class MainWindow(QMainWindow):
    """Main window coordinating visual-only navigation and status messages."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Simulador Didático de Propulsão de Aeronaves")
        self.resize(1400, 850)
        self.setMinimumSize(1060, 700)

        status_bar = QStatusBar()
        status_bar.setSizeGripEnabled(False)
        status_bar.showMessage("Protótipo visual — Versão 0.0.1")
        self.setStatusBar(status_bar)

        app_root = QWidget()
        app_root.setObjectName("appRoot")
        app_layout = QHBoxLayout(app_root)
        app_layout.setContentsMargins(0, 0, 0, 0)
        app_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.page_stack = QStackedWidget()
        self.page_stack.setObjectName("pageStack")
        self.page_stack.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.pages: dict[str, QWidget] = {
            "home": HomePage(),
            "new_simulation": NewSimulationPage(),
            "turbofan": TurbofanPage(),
            "turboprop": TurbopropPage(),
            "results": ResultsPage(),
            "comparison": ComparisonPage(),
            "case_library": CaseLibraryPage(),
            "help": HelpPage(),
        }
        for page in self.pages.values():
            self.page_stack.addWidget(page)

        self.page_stack.setCurrentWidget(self.pages["home"])
        self.sidebar.navigation_requested.connect(self._open_page)
        new_simulation_page = self.pages["new_simulation"]
        results_page = self.pages["results"]
        comparison_page = self.pages["comparison"]
        if isinstance(new_simulation_page, NewSimulationPage):
            new_simulation_page.status_message.connect(self.statusBar().showMessage)
        if isinstance(results_page, ResultsPage):
            results_page.status_message.connect(self.statusBar().showMessage)
        if isinstance(comparison_page, ComparisonPage):
            comparison_page.status_message.connect(self.statusBar().showMessage)

        app_layout.addWidget(self.sidebar)
        app_layout.addWidget(self.page_stack, 1)
        self.setCentralWidget(app_root)

        # TODO BACKEND INTEGRATION

    def _open_page(self, page_key: str) -> None:
        """Navigate among the five public prototype pages without backend work."""
        page = self.pages.get(page_key)
        if page is None:
            return
        self.page_stack.setCurrentWidget(page)
        self.sidebar.set_active_page(page_key)
        page_names = {
            "home": "Início",
            "new_simulation": "Nova Simulação",
            "results": "Resultados",
            "comparison": "Comparação",
            "help": "Ajuda",
        }
        self.statusBar().showMessage(f"Página “{page_names[page_key]}” aberta.")


def main() -> int:
    """Create and display the visual Qt application."""
    app = QApplication(sys.argv)
    app.setApplicationName("Simulador Didático de Propulsão de Aeronaves")
    app.setOrganizationName("Projeto Acadêmico")
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))

    app.setPalette(create_light_palette())
    app.setStyleSheet(APP_STYLE)

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
