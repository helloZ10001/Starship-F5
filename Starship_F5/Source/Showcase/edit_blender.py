"""Blender 5.2 · assemble the ten finished chapters on a 30 fps timeline.
Run with --app-template Video_Editing -P edit_blender.py
"""
from pathlib import Path
import bpy, json
if not bpy.app.background:raise RuntimeError("Run in a separate background Blender process")
src=Path(__file__).resolve().parent
base=src.parents[2]/'Extras'
def read(name):return json.loads((src/name).read_text(encoding='utf-8'))
chapters=read('chapters.json')
cues=read('captions.json')
assert len(chapters)==10 and len(cues)==35
scene=bpy.context.scene
scene.name='S30 + B12 · 星舰'
scene.frame_start=1
scene.frame_end=3600
scene.sync_mode='AUDIO_SYNC'
r=scene.render
r.fps=30
r.fps_base=1.0
r.resolution_x=3840
r.resolution_y=2160
r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1.0
r.use_sequencer=True
r.dither_intensity=0
r.image_settings.media_type='VIDEO'
r.ffmpeg.format='MPEG4'
r.ffmpeg.codec='H264'
r.ffmpeg.audio_codec='AAC'
r.ffmpeg.audio_bitrate=320
r.ffmpeg.audio_mixrate=48000
r.ffmpeg.audio_channels='STEREO'
r.ffmpeg.gopsize=60
r.ffmpeg.constant_rate_factor='CUSTOM'
r.ffmpeg.custom_constant_rate_factor=10
r.ffmpeg.ffmpeg_preset='BEST'
r.filepath='//Exports/Starship'
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.view_settings.exposure=0
scene.view_settings.gamma=1
scene.sequencer_colorspace_settings.name='sRGB'
ed=scene.sequence_editor or scene.sequence_editor_create()
ed.use_prefetch=False
ch={c.number:c for c in ed.channels}
for j,n in enumerate(['成片混音','章节画面','中文字幕'],1):ch[j].name=n
music=ed.strips.new_sound('声音 · 48 kHz',str(base/'Audio/Master.wav'),1,1)
music.sound.filepath='//Audio/Master.wav'
music.volume=1.0
music.show_waveform=True
assert music.frame_final_duration==3600
scene.timeline_markers.clear()
for i,((begin,label,_),(end,_,_)) in enumerate(zip(chapters,chapters[1:]+[[120,'','']]),1):
    t=round(begin*30)+1
    name=f'{i:02} · {label}'
    path=f'Clips/{i:02}.mp4'
    scene.timeline_markers.new(name,frame=t)
    st=ed.strips.new_movie(name,str(base/path),2,t)
    assert st.frame_final_duration==round((end-begin)*30) and abs(st.fps-30)<.001,(i,st.frame_final_duration,st.fps)
    st.filepath='//'+path
    st.blend_type='REPLACE'
    st.use_proxy=False
    st.colorspace_settings.name='sRGB'
    st.color_tag='COLOR_05' if i%2 else 'COLOR_04'
    if i==1:ed.active_strip=st
for i,(begin,end,label) in enumerate(cues,1):
    a=round((begin+.068)*30)+1;b=round((end-.088)*30)+1
    st=ed.strips.new_effect(f'CC {i:02}',type='TEXT',channel=3,frame_start=a,length=b-a)
    st.text=label
    st.font_size=64
    st.location=(.5,.065)
    st.alignment_x='CENTER'
    st.anchor_x='CENTER';st.anchor_y='CENTER'
    st.use_shadow=True
    st.shadow_color=(0,0,0,.88)
    st.use_outline=True
    st.outline_color=(.003,.006,.009,.78)
    st.outline_width=.047
ch[3].mute=True
for st in ed.strips:st.select=False
assert len(ed.strips)==46
scene.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='SEQUENCE_EDITOR':
        area.spaces.active.proxy_render_size='PROXY_50'
note=bpy.data.texts.new('00 · 剪辑说明.txt')
note.write('星舰 · 从一片瓦到一枚火箭\n\n通道 1 是双声道成片混音，通道 2 为十个 4K 章节，含技术标注。\n通道 3 是可编辑的中文字幕，默认静音。开启后可将中文烧录进画面。\n影片共 3,600 帧，30 fps，宽高比 16∶9。剪辑时可建立本地代理媒体。\n场景建模文件与可重建的标注源代码放在同级目录的 Starship_F5 文件夹中。\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'Starship_Edit.blend'),compress=True,relative_remap=False)
print('Verified 46 strips and 10 chapters')