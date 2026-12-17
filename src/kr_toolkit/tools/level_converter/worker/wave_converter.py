from ..dataclasses import Spawn, SubWave, Wave, WaveData
from .converter import Converter


class WaveConverter(Converter):
    """普通波次转换器。"""

    def run(self, plist_data: dict) -> WaveData:
        wave_data = WaveData(cash=plist_data["gold"])

        for wave in plist_data["waves"]:
            wave_group = Wave(interval=wave["interval"])
            for subwave in wave["subwaves"]:
                sub_wave = SubWave(
                    delay=subwave["interval"],
                    path_index=subwave["path_index"] + 1,
                )
                for spawn in subwave["spawns"]:
                    sub_wave.spawns.append(
                        Spawn(
                            creep=f"enemy_{spawn['enemy']}",
                            max=spawn["cant"],
                            max_same=0,
                            interval=spawn["interval"],
                            subpath=(
                                0
                                if spawn["fixed_sub_path"] < 0
                                else spawn["fixed_sub_path"] + 1
                            ),
                            interval_next=spawn["interval_next_spawn"],
                        )
                    )
                wave_group.sub_waves.append(sub_wave)
            wave_data.groups.append(wave_group)

        return wave_data
