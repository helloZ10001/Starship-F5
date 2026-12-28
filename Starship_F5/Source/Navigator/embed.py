"""Store the optional Blender guide as plain, inactive text in a new master.
Use with a background Blender process and an explicit --out path.
The delivered file was made with this script after the catalogue was built.
"""
import argparse,sys
from pathlib import Path
import bpy

root=Path(__file__).resolve().parents[2]
tag='01  星舰导航.py'
label='F5 Solid View'
note='在「脚本 / Scripting」工作区，将鼠标悬停于内置的星舰导航文本，按 Alt + P。\n'

def improve_view():
    sc=bpy.context.scene
    if sc.get(label)!='studio-1':
        for mat in bpy.data.materials:
            # These are viewport-display values. The Cycles node trees retain
            # all original physical parameters, masks and texture coordinates.
            if mat.metallic>.52 and mat.node_tree and mat.node_tree.nodes:
                mat.metallic*=.79
                mat.roughness=max(mat.roughness,min(.47,.392+.75*(mat.roughness-.28)))
        sc[label]='studio-1'
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                sh=a.spaces.active.shading
                sh.type='SOLID'
                sh.light='STUDIO'
                sh.studio_light='studio.sl'
                sh.background_type='VIEWPORT'
                sh.background_color=(.006,.012,.024)
                sh.color_type='MATERIAL'
                sh.show_shadows=True
                sh.show_specular_highlight=True
                sh.shadow_intensity=.27

def embed(path,output):
    assert bpy.app.background and bpy.data.filepath
    assert output!=Path(bpy.data.filepath).resolve() and output.suffix=='.blend'
    assert not output.exists(),'Use a fresh output file'
    sc=bpy.context.scene
    assert sc.name.startswith('05') and '01_Starship' in sc.objects
    assert sc.get('Counted TPS elements')==18350
    assert len(bpy.data.scenes)==4
    body=path.read_text(encoding='utf-8')
    compile(body,tag,'exec')
    assert 'def reveal_tab()' in body and 'PARTS=(' in body and 'S30F5_PT_main' in body
    text=bpy.data.texts.get(tag) or bpy.data.texts.new(tag)
    text.clear()
    text.write(body)
    text.use_fake_user=True
    text.use_module=False
    text.cursor_set(0,character=0)
    assert not text.filepath and text.as_string().rstrip()==body.rstrip()
    readme=next(t for t in bpy.data.texts if t.name.startswith('00  START HERE'))
    msg=readme.as_string()
    if note not in msg:
        readme.clear()
        readme.write(msg.replace('时间轴   1',note+'\n时间轴   1'))
        readme.cursor_set(0,character=0)
        assert note in readme.as_string()
    count=0
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type!='TEXT_EDITOR':continue
            ed=a.spaces.active
            ed.text=text
            ed.show_word_wrap=True
            ed.show_line_numbers=True
            ed.show_syntax_highlight=True
            ed.top=0
            count+=1
    assert count>0
    improve_view()
    output.parent.mkdir(exist_ok=True,parents=True)
    pref=bpy.context.preferences
    pref.use_preferences_save=False
    pref.filepaths.save_version=0
    pref.filepaths.file_preview_type='NONE'
    result=bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
    assert result=={'FINISHED'} and output.is_file()
    print('Saved master with optional text',tag,'in',str(output),output.stat().st_size,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--panel',type=Path,default=root/'星舰导航.py')
    opt=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    embed(opt.panel.resolve(),opt.out.resolve())
