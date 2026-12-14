# 听水潭与引泉回廊 · 原创音效

五段声音均由[合成脚本](../Tools/palace_audio.py)使用 Python 标准库生成。没有使用录音、第三方采样或外部音源。游戏直接加载[已导入的 SoundWave](../Content/PalaceAudio)，运行时不依赖 Python。

| 资源 | 时长 | 声音设计 | 源文件峰值 |
| --- | ---: | --- | ---: |
| S_Chime | 2.0 秒 | 铜钟。有轻微频差的泛音产生缓慢拍频，让余音留在石室中 | −3.6 dBFS |
| S_Splash | 0.4 秒 | 浅水脚步。低沉的踩水声之后是短促的上扬水滴 | −5.8 dBFS |
| S_Surge | 1.4 秒 | 涌浪。低音逐渐抬升，三层水声随脉冲变快 | −2.2 dBFS |
| S_Wheel | 3.0 秒 | 启动水轮。木构件九次敲击的间距逐渐缩短，叠加流水与溅水 | −2.6 dBFS |
| S_Clear | 2.0 秒 | 归静。以 G 宫五声音阶的 D、E、A、B、D、G 收束到钟声音高的高八度 | −2.9 dBFS |

源文件为 48 kHz、16 位单声道 PCM。各声部使用固定随机种子。导出前加入四组短延时反射，抑制直流偏置并收拢波尾。声音用于传递事件，判定时序仍由角色和遭遇逻辑驱动。静音时保留屏幕提示。

## 复现与检查

在工程根目录运行 `python3 -B Tools/palace_audio.py`，在 `Saved/PalaceAudio` 生成五个 WAV。脚本检查首尾采样、峰值余量和均方根幅度。已有资源可直接用以下命令读取验证。

```bash
E="${UE_ENGINE:-/Users/Shared/Epic Games/UE_5.9/Engine}"
ED="$E/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
"$ED" "$PWD/JinCi.uproject" -ModelContextProtocolPort=8626 \
  -JinCiImportPilgrim -JinCiCheckAudio -run=pythonscript \
  -script="$PWD/Tools/palace_audio_import.py" -nullrhi -unattended \
  -nop4 -nosound -NoSplash -NoShaderCompile -NoLiveCoding -stdout -FullStdOutLogOutput
```

在独立副本中首次导入时，确认目标目录为空，先生成 WAV，再从上述命令中去掉 `-JinCiCheckAudio`。为保护手工编辑，[导入脚本](../Tools/palace_audio_import.py)遇到同名资产会停止。

本次 UE 5.9 导入进程回读了五个 SoundWave，声道数均为一，时长与表格相符。日志末尾输出 `JC_AUDIO_VALID 5`。离线校验不涉及扬声器播放、响度平衡或实际场景遮挡。
