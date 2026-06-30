import traceback, math
from PIL import Image
from plistlib import load as load_plist
from pathlib import Path
import lib.config as config
from lib.log import setup_logger
from lib.classes import Vector2, Rect, Bounds
from lib.utils import run_decompiler

log = setup_logger(__name__)


def get_input_files() -> tuple[list[Path], list[Path]]:
    """
    扫描输入目录，获取所有需要处理的 .lua 和 .plist 文件
    """
    plist_files: list[Path] = []
    lua_files: list[Path] = []

    # 处理每个文件
    for item_file in config.input_path.glob("*.*"):
        match item_file.suffix.lower():
            case ".lua":
                lua_files.append(item_file)
            case ".plist":
                plist_files.append(item_file)

    return plist_files, lua_files


def save_image(image_file_name: str, image: Image.Image, atlas_base_name: Path) -> None:
    """
    保存图片到指定路径
    """
    # 创建输出目录（按图集名称分组）
    # 例如：atlas-0.plist -> atlas（移除序号部分）
    output_dir: Path = config.output_path / atlas_base_name
    output_dir.mkdir(exist_ok=True)

    # 保存精灵图片，使用PNG格式保留透明度
    output_file: Path = output_dir / image_file_name
    try:
        image.save(output_file, "PNG")
        log.info(f"🖼️ 生成图像: {output_file.name}")
    except IOError as e:
        log.error(f"❌ 保存图像失败: {output_file} - {str(e)}")


def split_plist_atlas(plist_files: list[Path]) -> None:
    """
    处理所有输入的 .plist 文件
    """
    for plist_file in plist_files:
        file_name: str = plist_file.name
        log.info(f"🔧 处理Plist文件: {file_name}")

        try:
            with open(plist_file, "rb") as file:
                plist_data: dict = load_plist(file)
        except Exception as e:
            log.error(f"❌ 加载Plist文件失败: {file_name} - {str(e)}")
            continue

        metadata: dict = plist_data.get("metadata")
        # 验证.plist文件格式（必须包含metadata部分）
        if not metadata:
            log.warning(f"⚠️ 无效的Plist文件格式，跳过: {file_name}")
            continue

        # 获取图集文件名（从metadata中）
        atlas_file_name: str = metadata.get(
            "realTextureFileName",
            metadata.get("textureFileName"),
        )
        if not atlas_file_name:
            log.warning(f"⚠️ 无法获取图集文件名，跳过: {file_name}")
            continue

        # 检查图集文件是否存在
        atlas_file: Path = config.input_path / atlas_file_name
        if not atlas_file.exists():
            log.warning(f"⚠️ 图集文件不存在: {atlas_file}，跳过")
            continue

        # 打开图集文件，确保使用 RGBA 模式以支持透明度
        if not atlas_file.exists():
            log.error(f"❌ 图集文件不存在: {atlas_file}")
            continue

        atlas_image: Image.Image = Image.open(atlas_file).convert("RGBA")

        frames: dict[str, dict] = plist_data.get("frames")
        if not frames:
            log.warning(f"⚠️ Plist文件中没有帧数据: {file_name}")
            continue

        # 处理每个帧（精灵）
        for frame_key, frame_data in frames.items():
            # 在图集中的位置和尺寸
            texture_rect: Rect = Rect.from_tuple(frame_data["textureRect"])
            crop_box: Bounds = Bounds.from_rect(texture_rect)

            is_rotated: bool = frame_data.get("textureRotated", False)
            # 如果精灵在图集中被旋转 90 度，调整裁剪框尺寸
            if is_rotated:
                # 旋转的精灵：宽高互换，需要调整裁剪框
                crop_box.right = texture_rect.position.x + texture_rect.size.h
                crop_box.bottom = texture_rect.position.y + texture_rect.size.w

            # 从图集中裁剪精灵区域
            try:
                cropped_image: Image.Image = atlas_image.crop(tuple(crop_box))
            except ValueError as e:
                log.error(f"❌ 裁剪区域超出图像范围: {crop_box} - {str(e)}")
                continue

            # 如果精灵被旋转，逆时针旋转 90 度恢复原始方向
            if is_rotated:
                # 注：Cocos2d中使用顺时针旋转，这里使用逆时针旋转恢复原始方向
                cropped_image = cropped_image.transpose(Image.ROTATE_90)

            # 计算在目标图集中的粘贴位置（居中并考虑偏移）
            # 公式：位置 = (原始尺寸 - 图集尺寸) / 2 + 偏移量
            offset: Vector2 = Vector2.from_tuple(frame_data["spriteOffset"])
            sprite_size: Vector2 = Vector2.from_tuple(frame_data["spriteSourceSize"])
            paste_position: Vector2 = Vector2(
                (sprite_size.w - texture_rect.size.w) / 2 + offset.x,
                (sprite_size.h - texture_rect.size.h) / 2 - offset.y,
            ).to_int()

            # 创建目标尺寸的透明背景图像（RGBA模式）
            result_image: Image.Image = Image.new(
                "RGBA", tuple(sprite_size), (0, 0, 0, 0)
            )

            # 将裁剪的精灵粘贴到正确位置
            # 使用精灵本身作为遮罩，保留透明度
            result_image.paste(cropped_image, tuple(paste_position), cropped_image)

            # 保存精灵图片
            atlas_base_name: str = plist_file.stem.split("-")[0]
            save_image(frame_key, result_image, atlas_base_name)


def split_lua_atlas(lua_files: list[Path]) -> None:
    """
    处理所有输入的 .lua 文件
    """
    opened_atlas: dict[str, Image.Image] = {}

    for lua_file in lua_files:
        log.info(f"🔧 处理Lua文件: {lua_file.name}")

        try:
            lua_data = config.lupa.execute(lua_file)
        except Exception as e:
            log.error(f"❌ 读取Lua文件失败: {lua_file.name} - {str(e)}")
            continue

        for sprite_name, sprite_data in lua_data.items():
            atlas_file: Path = Path(sprite_data["a_name"])
            atlas_image: Image.Image = opened_atlas.get(sprite_name)

            if not atlas_image:
                if not atlas_file.exists():
                    log.error(f"❌ 图集文件不存在: {atlas_file}")
                    continue

                atlas_image: Image.Image = Image.open(atlas_file).convert("RGBA")
                opened_atlas[sprite_name] = atlas_image

            crop_box: Bounds = Bounds.from_tuple(sprite_data["f_quad"])
            try:
                cropped_image: Image.Image = atlas_image.crop(tuple(crop_box))
            except ValueError as e:
                log.error(f"❌ 裁剪区域超出图像范围: {crop_box} - {str(e)}")
                continue

            # 创建目标尺寸的透明背景图像（RGBA模式）
            result_image: Image.Image = Image.new(
                "RGBA", tuple(sprite_data["size"]), (0, 0, 0, 0)
            )

            trim = sprite_data["trim"]
            paste_position: Vector2 = Vector2.from_tuple(trim[1], trim[2])

            # 将裁剪的精灵粘贴到正确位置
            # 使用精灵本身作为遮罩，保留透明度
            result_image.paste(cropped_image, tuple(paste_position), cropped_image)

            # 保存精灵图片
            atlas_base_name: str = atlas_file.stem.split("-")[0]
            save_image(sprite_name, result_image, atlas_base_name)

            for alias_name in sprite_data["alias"]:
                save_image(alias_name, result_image, atlas_base_name)


def main():
    global setting
    setting = config.setting["split_atlas"]

    # 步骤1: 获取所有需要处理的.plist文件
    plist_file_list, lua_file_list = get_input_files()
    if not plist_file_list or not lua_file_list:
        log.warning("⚠️ 未找到需要处理的文件")
        return False

    log.info(f"📋 找到 {len(plist_file_list)} 个 Plist 文件待处理")
    log.info(f"📋 找到 {len(lua_file_list)} 个 Lua 文件待处理")

    split_lua_atlas(lua_file_list)
    split_plist_atlas(plist_file_list)
