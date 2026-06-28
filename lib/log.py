import logging


log_level: int = logging.DEBUG
log_file: str = None


FORMATTER: logging.Formatter = logging.Formatter(
    fmt="[%(asctime)s]%(name)s|%(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)


def setup_logging(logger_name: str) -> logging.Logger:
    """
    设置日志配置

    Returns:
        Logger对象
    """
    # 创建logger
    logger: logging.Logger = logging.getLogger(logger_name)
    logger.setLevel(log_level)

    # 创建控制台处理器
    console_handler: logging.StreamHandler = logging.StreamHandler()
    console_handler.setLevel(log_level)

    # 创建文件处理器（如果需要）
    handlers: list[logging.StreamHandler] = [console_handler]
    if log_file:
        file_handler: logging.FileHandler = logging.FileHandler(
            log_file, encoding="utf-8"
        )
        file_handler.setLevel(logging.DEBUG)  # 文件记录更详细的日志
        handlers.append(file_handler)

    for handler in handlers:
        handler.setFormatter(FORMATTER)
        logger.addHandler(handler)

    return logger
