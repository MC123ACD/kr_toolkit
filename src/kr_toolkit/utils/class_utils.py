"""类工具函数模块。"""


def check_undefined_class_attr[T](cls: T, *attr_names: str) -> None:
    """
    检查类是否未定义指定属性。

    Args:
        cls (T): 类对象。
        *attr_names (str): 要检查的属性名。
    """
    for attr_name in attr_names:
        if hasattr(cls, attr_name):
            continue

        raise AttributeError(f"必须定义类属性: attr_name={attr_name} cls={cls} ")
