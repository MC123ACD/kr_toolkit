from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from typing import Any, ClassVar

from pydantic import GetCoreSchemaHandler, GetJsonSchemaHandler
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import core_schema

from kr_toolkit.utils.class_utils import check_undefined_class_attr


class BaseAnnotation[T](ABC):
    """注解基类。"""

    Q_TYPE: ClassVar[type[T]]
    """注解类型，子类必须定义。"""
    SCHEMA: ClassVar[core_schema.CoreSchema]
    """注解模式，子类必须定义。"""

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        check_undefined_class_attr(cls, "Q_TYPE", "SCHEMA")

    @classmethod
    def __get_pydantic_core_schema__(
        cls,
        _source_type: object,
        _handler: GetCoreSchemaHandler,
    ) -> core_schema.CoreSchema:
        json_schema = core_schema.chain_schema(
            [cls.SCHEMA, core_schema.no_info_plain_validator_function(cls.validate)]
        )
        python_schema = core_schema.union_schema(
            [core_schema.is_instance_schema(cls.Q_TYPE), json_schema]
        )
        serialization = core_schema.plain_serializer_function_ser_schema(cls.serialize)
        return core_schema.json_or_python_schema(
            json_schema=json_schema,
            python_schema=python_schema,
            serialization=serialization,
        )

    @classmethod
    def __get_pydantic_json_schema__(
        cls, _core_schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        return handler(cls.SCHEMA)

    @classmethod
    def validate(cls, value: Any) -> T:
        """验证值是否符合注解类型并返回转换后的注解类型。"""
        if isinstance(value, Mapping):
            return cls.Q_TYPE(*value.values())

        if isinstance(value, Sequence) and not isinstance(value, str):
            return cls.Q_TYPE(*value)

        return cls.Q_TYPE(value)

    @staticmethod
    @abstractmethod
    def serialize(value: T) -> Any:
        """将注解类型转换为值。"""
        ...
