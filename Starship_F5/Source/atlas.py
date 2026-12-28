"""A3, landscape. Orthographic renders are placed at model scale in mm.
Run with CPython and ReportLab after rendering orthos.py. Chinese and Latin
fonts are embedded as subsets from the local Windows Fonts directory.
"""
import sys,math,argparse,json,os
from pathlib import Path
sys.dont_write_bytecode=True
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from plate_plan import SPECS,physical

HERE=Path(__file__).resolve().parent
W,H=420.,297.
INK='#102637';PANEL='#F4F7FA';MUTED='#455D6B';LIGHT='#91A9B4'
ACCENT='#007181';HOT='#C5461D';HAIR='#B7CBD2';WHITE='#FFFFFF'
FONT={'cn':'msyh.ttc','bold':'msyhbd.ttc','regular':'segoeui.ttf','heavy':'segoeuib.ttf','mono':'consola.ttf','mb':'consolab.ttf'}

def point(x,y):
    return x*mm,(H-y)*mm

class Book:
    def __init__(self,opts):
        self.opts=opts
        opts.out.parent.mkdir(exist_ok=True,parents=True)
        for tag,file in FONT.items():
            pdfmetrics.registerFont(TTFont(tag,str(opts.fonts/file),subfontIndex=0))
        self.c=canvas.Canvas(str(opts.out),pagesize=(W*mm,H*mm),pageCompression=1)
        self.c.setTitle('星舰构型与分件图册  /  Starship - Flight 05')
        self.c.setSubject('S30 + B12  /  A3  /  Model reference plates')
        self.c.setAuthor('Flight 05  /  Independent 3D study')
        self.counts=json.loads((HERE.parent/'ModelStats.json').read_text(encoding='utf8'))
        self.used=set()
    def label(self,x,y,txt,size=10,face='cn',col=INK,align='l',turn=0):
        c=self.c;c.saveState();c.translate(*point(x,y));c.rotate(turn)
        c.setFillColor(HexColor(col));c.setFont(face,size)
        s=str(txt)
        w=pdfmetrics.stringWidth(s,face,size)
        if not turn:
            left=x-{'l':0,'c':.5,'r':1}[align]*w/mm
            assert left>=9 and left+w/mm<=W-9,(s,x,y,left,left+w/mm)
        {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](0,0,s)
        c.restoreState()
        return w/mm
    def path(self,ps,col=MUTED,wide=.22,dash=None,fill=None):
        c=self.c;c.saveState()
        c.setStrokeColor(HexColor(col));c.setLineWidth(wide*mm)
        c.setLineJoin(1);c.setLineCap(1)
        if dash:c.setDash([u*mm for u in dash])
        p=c.beginPath();p.moveTo(*point(*ps[0]))
        for pos in ps[1:]:p.lineTo(*point(*pos))
        if fill:c.setFillColor(HexColor(fill));p.close()
        c.drawPath(p,stroke=1 if wide else 0,fill=1 if fill else 0)
        c.restoreState()
    def line(self,x,y,u,v,col=HAIR,wide=.18,dash=None):
        self.path([(x,y),(u,v)],col,wide,dash)
    def rect(self,x,y,w,h,fill):
        c=self.c;c.setFillColor(HexColor(fill));c.rect(x*mm,(H-y-h)*mm,w*mm,h*mm,stroke=0,fill=1)
    def dot(self,x,y,r=.75,col=HOT,outline=True):
        c=self.c;c.setFillColor(HexColor(col))
        if outline:c.setStrokeColor(HexColor(WHITE));c.setLineWidth(.26*mm)
        c.circle(*point(x,y),r*mm,stroke=int(outline),fill=1)
    def openpage(self,num,title,sub):
        c=self.c;c.bookmarkPage('sheet'+str(num));c.addOutlineEntry(title,'sheet'+str(num),0,False)
        self.rect(0,0,W,H,WHITE)
        self.label(15,24.3,'%02d'%num,28,'mb',ACCENT)
        self.line(31,15,31,25.2,HAIR,.34)
        tw=self.label(37,24.1,title,25,'bold')
        self.label(44+tw,23.45,sub,11,'mb',MUTED)
        self.label(405,18.2,'STARSHIP     /     FLIGHT  05',12,'mb',INK,'r')
        self.label(405,24.3,'S30  +  B12     /     2024.10.13',10,'mono',MUTED,'r')
        self.line(15,31,405,31,INK,.42)
        self.line(15,31,31,31,ACCENT,1)
    def endpage(self,num,note):
        self.line(15,267,405,267,INK,.32)
        self.label(15,275.5,'打印校准',10,'bold',INK)
        self.label(15,282,'A3   /   100%',9.5,'mb',MUTED)
        x=37;y=277
        for i in range(5):
            if not i%2:self.rect(x+i*10,y,10,1.44,INK)
        self.line(x,y,x+50,y,INK,.18);self.line(x,y+1.44,x+50,y+1.44,INK,.18)
        for k in range(6):self.line(x+k*10,y-.73,x+k*10,y+2.2,INK,.21)
        self.label(x,274.7,'0',9,'mono',MUTED)
        self.label(x+50,274.7,'50 mm',9,'mono',MUTED,'r')
        self.line(96,272,96,282.8,HAIR,.25)
        self.label(105,275.7,note,10.5,'cn',INK)
        self.label(105,282,'尺寸均取自三维模型。细小附件、管路和内部结构根据公开影像推测，仅供模型对照。',9.6,'cn',MUTED)
        self.label(405,276,'F05  /  MODEL STUDY',11,'mb',ACCENT,'r')
        self.label(405,282,'A3     %02d  /  03'%num,10,'mono',MUTED,'r')
        self.c.showPage()
    def image(self,name,x,y):
        w,h=physical(name)
        f=self.opts.dir/(name+'.png')
        self.used.add(name)
        assert x-w/2>=10 and x+w/2<=410 and y-h/2>=31 and y+h/2<=265,(name,x,y,w,h)
        if not self.opts.layout:
            self.c.drawImage(str(f),(x-w/2)*mm,(H-y-h/2)*mm,w*mm,h*mm,mask='auto')
        else:
            self.rect(x-w/2,y-h/2,w,h,PANEL)
            self.label(x,y,name,9,'mono',LIGHT,'c')
    def panel(self,x,y,code,name,scale=None):
        self.label(x,y,code,12,'mb',ACCENT)
        t=self.label(x+7,y,name,12,'bold',INK)
        if scale:self.label(x+12+t,y,'1 : '+str(scale),10.8,'mb',ACCENT)
    def tip(self,x,y,v=(1,0),size=1.93,col=MUTED):
        u,w=v
        self.path([(x,y),(x+u*size-w*size*.19,y+w*size+u*size*.19),
                   (x+u*size+w*size*.19,y+w*size-u*size*.19)],col,0,None,col)
    def dimension(self,x1,x2,y,value,size=11,col=MUTED):
        self.line(x1,y,x2,y,col,.19)
        self.tip(x1,y,col=col);self.tip(x2,y,(-1,0),col=col)
        self.label((x1+x2)*.5,y-1.45,value,size,'mb',col,'c')
    def leader(self,x,y,u,v,txt,side=1,col=MUTED):
        tx=u+side*3
        tw=pdfmetrics.stringWidth(txt,'cn',10.1)/mm
        self.path([(x,y),(u,v),(tx+side*tw,v)],WHITE,.42)
        self.path([(x,y),(u,v),(tx+side*tw,v)],col,.205)
        self.dot(x,y)
        self.label(tx,v-1.25,txt,10.1,'cn',INK,'l' if side>0 else 'r')
    def rise(self,x,y1,y2,txt,side=1):
        self.line(x,y1,x,y2,ACCENT,.22)
        self.tip(x,y1,(0,1),col=ACCENT);self.tip(x,y2,(0,-1),col=ACCENT)
        for ypos in (y1,y2):self.line(x-2.2,ypos,x+2.2,ypos,ACCENT,.22)
        self.label(x+side*3.6,(y1+y2)/2+1.2,txt,11,'mb',ACCENT,'l' if side>0 else 'r')
    def vehicle(self):
        self.openpage(1,'星舰总装与纵剖','VEHICLE  /  ORTHOGRAPHIC PROJECTIONS')
        x0=30.;k=2.5;end=x0+121*k;b=x0+69*k;s=x0+71*k
        centre=x0+60.5*k
        self.line(348,37,348,260,HAIR,.22)
        self.label(377.4,42,'轴向投影',11,'bold',INK,'c')
        self.label(377.4,48,'1 : 400',10,'mb',ACCENT,'c')
        self.dimension(x0,end,40.6,'121 m',12,INK)
        for x in [x0,b,s,end]:
            self.line(x,38.5 if x in (x0,end) else 48,x,61,LIGHT,.2)
            for ya,yb in ((60.9,104),(127,174),(197,244)):
                self.line(x,ya,x,yb,HAIR,.14,[1.1,1.1])
        self.dimension(x0,b,51.,'B12     /     69 m')
        self.dimension(s,end,51.,'S30     /     50 m')
        self.line(b,51,s,51,ACCENT,.32)
        self.line((b+s)/2,51,(b+s)/2,46,ACCENT,.28)
        self.label((b+s)/2,45,'HSR   /   2 m',10,'mb',ACCENT,'c')
        for i,(name,y,code,title) in enumerate([('lee',81,'A','背风面'),('wind',151,'B','迎风面'),('section',221,'C','纵向剖视')]):
            self.line(19,y,341,y,LIGHT,.17,[4,.8,.5,.8])
            self.image(name,centre,y)
            self.panel(15,y+30,code,title,400)
            if i<2:self.line(15,y+37,340,y+37,HAIR,.16)
        self.leader(x0+15*k,88,84,111,'整流罩')
        self.leader(x0+67.8*k,96,185,111,'栅格舵',-1)
        self.leader(x0+101.94*k,81,300,111,'载荷舱门')
        self.leader(x0+34.23*k,158.8,100,181,'筒段焊缝',-1)
        self.leader(x0+77*k,168,202,181,'后翼',-1)
        self.leader(x0+91*k,154,246,181,'隔热瓦')
        self.leader(x0+113.2*k,165,324,181,'前翼')
        self.leader(x0+6.0*k,222,70,251,'助推器动力段')
        self.leader(x0+43.96*k,221,159,251,'贮箱共底')
        self.leader(x0+73.7*k,223,235,251,'飞船动力段')
        self.leader(x0+112*k,226,296,251,'头部桁架',-1)
        for name,y,title,second in [('b12_end',76,'助推器底视','3 + 10 + 20'),('s30_end',146,'飞船底视','3 SL + 3 RVac'),('hsr_end',216,'热分离环俯视','HSR')]:
            self.image(name,377.4,y)
            self.label(377.4,y+30,title,10.4,'bold',INK,'c')
            self.label(377.4,y+36,second,10,'mb',MUTED,'c')
        self.endpage(1,'主筒段直径 9 m。整箭各视图均为 1∶400，打印后从助推器底端至鼻尖应为 302.5 mm。')

    def propulsion(self):
        self.openpage(2,'级间连接与发动机','STAGING  /  PROPULSION')
        self.line(209,37,209,259,HAIR,.22)
        self.panel(15,41,'A','分离位置',125);self.panel(218,41,'B','猛禽发动机',25)
        self.label(201,41,'FRAME  120',10,'mb',MUTED,'r')
        self.label(405,41,'RAPTOR  2   /   RVAC',10,'mb',MUTED,'r')
        x=108;y=153
        z=lambda height:y+(77.8-height)*8
        self.line(x,47,x,259,LIGHT,.18,[4,1,1,1])
        for height in [69,71,75.3,77.3,86]:self.line(21,z(height),192,z(height),HAIR,.17,[1.25,1])
        self.image('split',x,y)
        self.line(18,47,198,47,HAIR,.22)
        self.line(18,259,198,259,HAIR,.22)
        self.rise(25,z(75.3),z(69),'6.3 m')
        self.rise(190,z(86),z(71),'15 m',-1)
        self.leader(108,z(86.4),85,108,'飞船尾裙',-1)
        self.leader(114,z(76.81),144,137,'排气开窗')
        self.leader(72.7,z(76.9),61,141,'热分离环',-1)
        self.leader(157.8,z(67.71),143,206,'栅格舵')
        for h in (69,71,86):self.label(202,z(h)+1,str(h)+' m',9,'mono',ACCENT,'r')
        xc,yc=310,153
        base=yc+1.775*40
        sl=xc-1.304*40;rv=xc+.773*40
        self.line(219,base,405,base,LIGHT,.17)
        for xx in [sl,rv]:self.line(xx,67,xx,base+4,LIGHT,.17,[4,.9,.5,.9])
        self.image('pair',xc,yc)
        self.label(sl,57,'海平面型',12,'bold',INK,'c')
        self.label(sl,63,'SEA LEVEL',10,'mb',MUTED,'c')
        self.label(rv,57,'真空型',12,'bold',INK,'c')
        self.label(rv,63,'VACUUM',10,'mb',MUTED,'c')
        for location,r,label in [(sl,.568,'1.14 m'),(rv,1.176,'2.35 m')]:
            a=location-r*40;b=location+r*40
            self.line(a,base+1,a,base+16,LIGHT,.17)
            self.line(b,base+1,b,base+16,LIGHT,.17)
            self.dimension(a,b,base+13,label,11,INK)
        self.leader(257,141.6,236,116,'控制盒',-1)
        self.leader(345,114,375,92,'动力头')
        self.leader(367,199,388,175,'喷管')
        self.label(xc,253,'两台发动机以喷管出口对齐。标注值为模型下缘外径的近似值。',10,'cn',MUTED,'c')
        self.endpage(2,'以助推器底部为零点。飞船和热分离环分别上移 15 m 和 6.3 m，便于查看接口。')
    def protection(self):
        self.openpage(3,'热防护系统','THERMAL PROTECTION  /  DETAILS')
        self.line(209,37,209,259,HAIR,.22)
        self.panel(15,41,'A','鼻锥与前翼',100)
        self.panel(218,41,'B','七片瓦分层样件',5)
        self.label(201,41,'S30    /    TPS',10,'mb',MUTED,'r')
        self.label(405,41,'FRAME  001',10,'mb',MUTED,'r')
        x=108;y=139
        self.line(x,46,x,232,LIGHT,.17,[4,.9,.5,.9])
        self.image('forward',x,y)
        self.line(15,232,201,232,HAIR,.22)
        self.leader(108,52.1,86,57,'陶瓷鼻帽',-1)
        self.leader(91,98,62,77,'鼻锥隔热瓦',-1)
        self.leader(63,161,45,192,'翼根密封',-1)
        self.leader(166,133,181,102,'前翼')
        self.leader(139,191,168,214,'筒段隔热瓦')
        self.label(15,244,'模型计数',11,'bold',INK)
        for xx,lab,num in [(55,'筒段',11521),(91,'鼻锥',3431),(127,'四翼与翼根',3398),(171,'合计',self.counts['tps'])]:
            self.label(xx,244,lab,9.7,'cn',MUTED)
            self.label(xx,254,f'{num:,}',17,'mb',ACCENT if xx==171 else INK)
        assert self.counts['tps']==11521+3431+3398
        self.image('coupon',310,129)
        self.leader(299,73,263,56,'陶瓷瓦',-1)
        self.leader(365,121,380,106,'隔热毡')
        self.leader(266,151,245,146,'烧蚀层',-1)
        self.leader(356.5,179.1,380,194,'钢壳')
        self.image('back',250,231)
        self.panel(288,219,'C','中心瓦背面',5)
        self.label(288,229,'平面样件上有 7 片陶瓷瓦和 21 个固定销。',10.4,'cn',INK)
        self.label(288,236,'每片瓦的背面有三条呈放射状分布的卡槽。',10.4,'cn',INK)
        self.label(288,248,'在热防护场景切换到第 220 帧，可观察翻面。',9.9,'cn',MUTED)
        self.leader(238.7,237.7,233,257,'卡槽',-1)
        self.endpage(3,'分层图中的间距为展示而放大。计数仅统计飞船表面的模型单元，未重复计算右侧样件。')
    def make(self):
        self.vehicle();self.propulsion();self.protection()
        assert self.used==set(SPECS)
        self.c.save()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--dir',type=Path,required=True,help='Output of orthos.py')
    p.add_argument('--fonts',type=Path,default=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts')
    p.add_argument('--out',type=Path,default=HERE.parent/'output'/'pdf'/'Starship_F5_Atlas.pdf')
    p.add_argument('--layout',action='store_true',help='Check typography with image placeholders')
    args=p.parse_args()
    Book(args).make()
    print(args.out)
