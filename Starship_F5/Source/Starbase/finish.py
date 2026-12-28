"""Finish a freshly generated Starbase project in a new .blend file.
No auto-run text, file handlers or global configuration changes.
"""
import argparse,sys
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
import bpy,skydome,orbit
from mathutils import Vector

GUIDE='01  发射场导航.py'

def finish(output):
    assert bpy.app.background and bpy.data.filepath
    if output.exists() or output.suffix.lower()!='.blend':
        raise ValueError('Supply a fresh .blend output path')
    ctx=bpy.context
    scenes=sorted(bpy.data.scenes,key=lambda s:s.name)
    assert [s.name[:2] for s in scenes]==['12','13','14','15']
    sc=scenes[0]
    assert sc==ctx.scene and sc.frame_current==1
    assert not sc.get('F5 guide') and not bpy.data.texts.get(GUIDE)
    sc['F5 guide']='Scripting  /  Alt + P  /  发射场'
    # A newly updated master already carries the refined metal display
    # values. A file built before that change still needs the same adjustment.
    master_old=any(m.name.startswith('01  /  304L') and m.metallic>.85 for m in bpy.data.materials)
    for mat in bpy.data.materials:
        if (master_old or mat.name.startswith('GSE    /')) and mat.metallic>.52 and mat.node_tree:
            mat.metallic*=.79
            mat.roughness=max(mat.roughness,min(.47,.392+.75*(mat.roughness-.28)))
    for s in scenes:
        ctx.window.scene=s
        if s==scenes[-1]:
            original=s.camera
            frame=s.frame_current
            cam=orbit.camera(s)
            s.frame_set(frame)
            ctx.view_layer.update()
            cam.hide_set(True)
            s.camera=original
    ctx.window.scene=sc
    ctx.view_layer.update()
    panel=(here/'panel.py').read_text(encoding='utf-8')
    compile(panel,GUIDE,'exec')
    txt=bpy.data.texts.new(GUIDE)
    txt.write(panel)
    txt.use_fake_user=True
    txt.use_module=False
    txt.cursor_set(0,character=0)
    assert not txt.filepath
    readme=next(t for t in bpy.data.texts if t.name.startswith('00    START'))
    body=readme.as_string()
    readme.clear()
    readme.write(body.replace('初始窗口按小键盘', '在「脚本」工作区，将鼠标放在内置导航文本中按 Alt + P，打开「发射场」面板。\n场景 15 的 Orbit 相机记录了 240 帧竖屏跟拍路径。面板可恢复 9∶16 取景。\n\n初始窗口按小键盘'))
    readme.cursor_set(0,character=0)
    for screen in bpy.data.screens:
        for a in screen.areas:
            space=a.spaces.active
            if a.type=='TEXT_EDITOR':
                space.text=txt
                space.show_word_wrap=True
                space.show_line_numbers=True
                space.show_syntax_highlight=True
                space.top=0
            if a.type!='VIEW_3D':continue
            rv=space.region_3d
            rv.view_rotation=skydome.ray(-115,9.72).to_track_quat('Z','Y')
            rv.view_location=Vector((0,14,71))
            rv.view_distance=226.
            sh=space.shading
            sh.type='SOLID'
            sh.light='STUDIO'
            sh.studio_light='studio.sl'
            sh.background_type='VIEWPORT'
            sh.background_color=(.114,.168,.242)
            sh.color_type='MATERIAL'
            sh.show_shadows=True
            sh.show_specular_highlight=True
            sh.shadow_intensity=.25
    output.parent.mkdir(exist_ok=True,parents=True)
    pref=ctx.preferences
    pref.use_preferences_save=False
    pref.filepaths.save_version=0
    pref.filepaths.file_preview_type='NONE'
    result=bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
    assert result=={'FINISHED'} and output.is_file()
    print('Finished the site project',str(output),output.stat().st_size,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    finish(opt.out.resolve())

