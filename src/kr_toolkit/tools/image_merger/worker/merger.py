from PIL import Image

from kr_toolkit.mvc.worker import BaseSubWorker
from kr_toolkit.packages.logger import log

from ..dataclasses import ImageData
from ..model import Model


class Merger(BaseSubWorker[Model]):
    """图像合并器。"""

    def run(self, image_groups: list[list[ImageData]]) -> list[ImageData]:
        """将任务中的图像按顺序叠加到底图上。"""
        result_image_data_list: list[ImageData] = []
        merged_group: list[ImageData] = image_groups[0]
        for overlay_group in image_groups[1:]:
            for index in range(len(merged_group)):
                merged_image_data: ImageData = merged_group[index]

                try:
                    overlay_image_data: ImageData = overlay_group[index]
                except IndexError:
                    log.warning(
                        f"合并图像: index={index} merged={merged_image_data.file} overlay={overlay_image_data.file} 超出范围"
                    )
                    continue

                merged_image_data.image = Image.alpha_composite(
                    merged_image_data.image, overlay_image_data.image
                )
                result_image_data_list.append(merged_image_data)
                log.debug(
                    f"合并图像: index={index} merged={merged_image_data.file} overlay={overlay_image_data.file}"
                )
                self.progress_stage()

        return result_image_data_list
