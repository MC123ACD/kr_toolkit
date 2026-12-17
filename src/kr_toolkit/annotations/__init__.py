"""注解包，用于通过 `Pydantic` 将各种类型序列化为 JSON 字符串，JSON 反序列化为对应类型。"""

from .base_annotation import BaseAnnotation
from .q_color_annotation import QColorAnnotation
from .q_key_sequence_annotation import QKeySequenceAnnotation
from .q_margins_annotation import QMarginsAnnotation
from .q_margins_f_annotation import QMarginsFAnnotation
from .q_point_annotation import QPointAnnotation
from .q_point_f_annotation import QPointFAnnotation
from .q_rect_annotation import QRectAnnotation
from .q_rect_f_annotation import QRectFAnnotation
from .q_size_annotation import QSizeAnnotation
from .q_size_f_annotation import QSizeFAnnotation
from .q_time_annotation import QTimeAnnotation
