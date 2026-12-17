class Person:
    def __init__(self, name):
        self._name = name

    def get_name(self):
        return self._name

    def set_name(self, value):
        if not isinstance(value, str):
            raise TypeError("name 必须是字符串")
        self._name = value

    # 直接指定 fget 和 fset
    name: str = property(get_name, set_name)
    """姓名。"""


p = Person("Alice")
print(p.name)  # Alice
p.name = "Bob"  # 触发 set_name
print(p.name)  # Bob
