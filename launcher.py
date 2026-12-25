from pathlib import Path
import tkinter as tk
from tkinter import ttk,messagebox
import os,json,sys,threading,queue,ctypes as ct,traceback,subprocess
import types
from tkinter import filedialog
import hashlib,shutil,tempfile,msvcrt,ctypes.wintypes
from setup_runtime import NAME,install
import disc
package=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
root=Path(os.environ['LOCALAPPDATA'])/'BB-Arena'
root.mkdir(parents=True,exist_ok=True)
if sys.stdout is None:sys.stdout=open(os.devnull,'w')
if sys.stderr is None:sys.stderr=open(os.devnull,'w')
bb=root/NAME
sys.path.insert(0,str(bb))
game=None
u=ct.windll.user32
u.SetProcessDPIAware()
voices=dict(zip(['Английская','Французская','Немецкая','Испанская','Итальянская','Шведская','Нидерландская'],'english french german spanish italian swedish dutch'.split()))
profiles=['Совместимость · FBO','Точный режим · FSI','Исходный · FBO','Баланс · Vulkan FBO','Текстуры · Vulkan FBO']
config=root/'settings.json'
def data_for(voice,skip=False):
 src=game
 if not skip and voice=='english':return src
 dst=root/'VoiceData'/hashlib.sha256(str(src).encode()).hexdigest()[:16]/(('fast-' if skip else '')+voice)
 if dst.is_relative_to(src):raise ValueError('Choose a separate game directory')
 if (dst/'ready').exists():return dst
 for path in src.rglob('*'):
  if not path.is_file():continue
  rel=path.relative_to(src)
  if skip and path.name in {'client_4_3.pam','nelvana_4_3.pam','now_logo_4_3.pam','pa_logo_4_3.pam','opening_4_3.pam'}:continue
  original=path
  if rel.parts[:3]==('media','sound','english'):
   original=src/'media/sound'/voice/path.name
  if path.name=='intro_4_3_eng.pam':original=path.with_name('intro_4_3_'+voice[:3]+'.pam')
  out=dst/rel
  out.parent.mkdir(exist_ok=True,parents=True)
  if not out.exists():
   try:os.link(original,out)
   except OSError:
    partial=out.with_suffix(out.suffix+'.partial')
    shutil.copyfile(original,partial);partial.replace(out)
 (dst/'ready').touch()
 return dst
def flags(s):
 mode=profiles.index(s['gpu'])
 scale='1'
 gen=s.get('fps')=='60'
 read={'Полное':'full','По запросу':'some','Быстрое':'fast','Выкл.':'none'}.get(s.get('read'),'none' if mode==2 else 'fast' if mode==3 else 'full')
 af={'16×':5,'8×':4,'4×':3,'2×':2,'По игре':-1,'Выкл.':0}[s.get('af','16×')]
 aa={'FXAA':'fxaa','FXAA Extreme':'fxaa_extreme','Выкл.':'none'}[s.get('aa','FXAA')]
 backend='xinput' if s.get('pad')==pads[1] else 'sdl'
 soft,hard={'384 / 768 МБ':(384,768),'512 / 1024 МБ':(512,1024),'768 / 1536 МБ':(768,1536)}[s.get('cache','384 / 768 МБ')]
 fast=s.get('export','По профилю')
 delayed=(mode in (2,3) and read!='full') if fast=='По профилю' else fast=='Отложенная'
 return ['--async_shader_compilation='+str(s.get('async',mode!=4)).lower(),
 '--clear_memory_page_state=true','--readback_memexport=true',
 '--texture_cache_memory_limit_soft='+str(soft),'--texture_cache_memory_limit_hard='+str(hard),
 '--audio_maxqframes='+s.get('audio','5').split()[0],'--mnk_mode='+str(s['keys']).lower(),'--keybind_x=X','--keybind_y=Y','--keybind_rstick_press=R',
 '--keybind_dpad_up=Up','--keybind_dpad_left=Left','--keybind_dpad_down=Down','--keybind_dpad_right=Right',
 '--keybind_rstick_up=I','--keybind_rstick_left=J','--keybind_rstick_down=K','--keybind_rstick_right=L',
 '--keybind_left_trigger=Q','--keybind_right_trigger=E','--keybind_start=Return','--keybind_a=Space','--keybind_b=Backspace',
 '--render_target_path_vulkan='+('fsi' if mode==1 else 'fbo'),'--readback_resolve='+read,
 '--readback_resolve_half_pixel_offset='+str(int(scale)>1 and read!='none').lower(),
 '--readback_memexport_fast='+str(delayed).lower(),'--draw_resolution_scale_x='+scale,'--draw_resolution_scale_y='+scale,
 '--input_backend='+backend,'--anisotropic_override='+str(af),'--swap_post_effect='+aa,
 '--depth_float24_convert_in_pixel_shader='+str(mode==3 or (mode in (0,4) and s.get('depth',False))).lower(),
 '--depth_float24_round='+str(s.get('depth',False)).lower(),'--present_dither='+str(s.get('dither',False)).lower(),
 '--fullscreen='+str(s['full'] and not gen).lower(),'--vsync='+str(s['sync'] or gen).lower()]
events=queue.Queue();display=queue.Queue();stop=threading.Event()
pid=0;hints=queue.Queue();runtime=None
def run(s):
 global pid
 try:
  import launch,launch_support
  path=data_for(voices[s['voice']],s.get('skip',True))
  orig=launch.supervise
  def supervise(cmd,*args):
   cmd=[('--game_data_root='+str(path)) if v.startswith('--game_data_root=') else v for v in cmd]
   global runtime
   runtime=Path(next(v.split('=',1)[1] for v in cmd if v.startswith('--log_file=')))
   if s.get('separate',False):
    cache=bb/'user-data'/'cache-textures'/('fsi' if s['gpu']==profiles[1] else 'fbo')
    cache.mkdir(parents=True,exist_ok=True)
    cmd=['--cache_root='+str(cache) if v.startswith('--cache_root=') else v for v in cmd]
   return orig(cmd+flags(s),*args)
  launch.supervise=supervise
  create=subprocess.Popen
  def spawn(cmd,*a,**kw):
   global pid
   if 'battle-brawlers.exe' in str(cmd[0]):
    kw['env']=dict(kw.get('env') or os.environ,BB_ARENA_ALPHA='1' if s.get('arena_alpha',True) else '0')
   child=create(cmd,*a,**kw)
   if 'battle-brawlers.exe' in str(cmd[0]):pid=child.pid
   return child
  launch_support.subprocess=types.SimpleNamespace(**{**vars(subprocess),'Popen':spawn})
  parse=launch_support.parse_screen
  def screen(payload):
   e=parse(payload)
   if e:
    if s.get('tips'):hints.put(e)
   return e
  launch_support.parse_screen=screen
  sys.argv=['launch.py','--game-dir',str(game),'--no-speech']
  if launch.main():raise RuntimeError('Порт завершился с ошибкой. Проверь журнал запуска.')
 except Exception:
  (root/'start-error.log').write_text(traceback.format_exc(),encoding='utf8')
  display.put(None)
 finally:stop.set()
def finder_running():
 result=subprocess.run(['tasklist.exe','/FI','IMAGENAME eq battle-brawlers.exe','/NH'],capture_output=True,creationflags=0x08000000)
 return b'battle-brawlers.exe' in result.stdout.lower()
def finder():
 found=[]
 @ct.WINFUNCTYPE(ct.c_bool,ct.c_void_p,ct.c_void_p)
 def check(h,l):
  p=ct.c_ulong()
  u.GetWindowThreadProcessId(h,ct.byref(p))
  if p.value==pid and u.IsWindowVisible(h):
   title=ct.create_unicode_buffer(256);u.GetWindowTextW(h,title,256)
   if 'battle_brawlers' in title.value:found.append(h)
  return True
 u.EnumWindows(check,0)
 return found[0] if found else 0
import time,re
pads=['Клавиатура','Xbox · XInput','PlayStation · SDL']
layouts=[
 ['Пробел','Backspace','Y','X','Enter','Tab','WASD','IJKL','Q / E','1 / 3'],
 ['A','B','Y','X','Start','Back','LS','RS','LT / RT','LB / RB'],
 ['×','○','△','□','Options','Share','L3 стик','R3 стик','L2 / R2','L1 / R1']]
def hint(e,index):
 text=hint_raw(e,index)
 if lang=='English':
  for key in EN:
   if key.startswith('] '):text=text.replace(key,EN[key])
 return text
def hint_raw(e,index):
 a,b,y,x,start,back,left,right,trig,shoulder=map(tr,layouts[index])
 src=e.get('source','')
 if e.get('kind')=='closed':src=''
 if src=='title':return f'[{a}] Продолжить'
 if src=='battle_selection':return f'[{left}] Выбор бакугана    [{a}] Выбрать    [{b}] Назад'
 if src in ('menu','creator','popup','save','settings','message','status') or src.startswith('vs_'):
  return f'[{left}] Выбор    [{a}] ОК    [{b}] Назад    [{start}] Start'
 return f'A → {a}    B → {b}    X → {x}    Y → {y}    Back → {back}    Start → {start}'
def preset(index):
 if index==4:
  arena=preset(3)
  arena.update(aa='Выкл.',af='4×',depth=False,native=False,clean='Выкл.',full=False,sharp='40')
  return arena
 strict=index==3
 values=dict(gpu=profiles[(0,3,1,4)[index]],scale='1×',
             read='Полное' if strict else 'По профилю',depth=index!=2,af='По игре' if index!=2 else '16×',
             aa='FXAA',dither=False,sync=True,
             clean='Арена · полосы',sharp='20',cache='512 / 1024 МБ' if strict else '384 / 768 МБ',
             export='Синхронная' if strict else 'По профилю',separate=strict)
 values['async']=not strict
 values['native']=False
 return values
def settings(app,prefs):
 prefs=dict(prefs)
 tabs=ttk.Notebook(app);tabs.pack(padx=22,pady=4,fill='both')
 items={}
 def page(name):
  nonlocal box
  box=tk.Frame(tabs,bg='#18283c',padx=18,pady=6);tabs.add(box,text='  '+tr(name)+'  ')
 def row(k,title,opts,default=None):
  line=tk.Frame(box,bg='#18283c');line.pack(fill='x',pady=3)
  tk.Label(line,text=tr(title),bg='#18283c',fg='white',font=('Segoe UI',11)).pack(side='left')
  val=prefs.get(k,default)
  items[k]=tk.StringVar(value=val if val in opts else opts[0])
  combo=ttk.Combobox(line,values=[tr(x) for x in opts],state='readonly',width=25,font=('Segoe UI',10))
  combo.pack(side='right',padx=(22,0))
  combo.current(opts.index(items[k].get()))
  combo.bind('<<ComboboxSelected>>',lambda _:items[k].set(opts[combo.current()]))
  items[k].trace_add('write',lambda *_:combo.current(opts.index(items[k].get())))
 def check(k,title,d):
  items[k]=tk.BooleanVar(value=prefs.get(k,d))
  tk.Checkbutton(box,text=tr(title),variable=items[k],bg='#18283c',fg='white',activebackground='#18283c',activeforeground='#69deea',selectcolor='#101b2c',font=('Segoe UI',11)).pack(anchor='w',pady=2)
 def note(t):
  l=tk.Label(box,text=tr(t),font=('Segoe UI',10),fg='#b9daef',bg='#18283c',justify='left',wraplength=455)
  l.pack(anchor='w',pady=4);return l
 box=None
 page('Игра')
 items['fps']=tk.StringVar(value='60' if str(prefs.get('fps'))=='60' else '30')
 rates=tk.Frame(box,bg='#18283c');rates.pack(fill='x',pady=4)
 for rate in ('30','60'):
  tk.Radiobutton(rates,text=rate+' FPS',value=rate,variable=items['fps'],indicatoron=False,selectcolor='#69deea',bg='#d6e0e9',fg='#101b2c',font=('Segoe UI',11,'bold'),pady=3).pack(side='left',expand=True,fill='x',padx=2)
 note('30 FPS — штатный режим. 60 FPS — с генерацией промежуточных кадров в окне.')
 check('skip','Пропустить логотипы и начальную заставку',False)
 row('pad','Устройство',pads)
 check('tips','Подсказки кнопок поверх игры',False)
 note('Выбери ISO или папку с default.xex и media.' if lang!='English' else 'Choose an ISO or a folder with default.xex and media.')
 page('Звук')
 row('voice','Озвучка',list(voices))
 row('audio','Очередь аудио',['5 · Короткая','4 · Минимальная','6 · Средняя','8 · Стандартная','12 · Увеличенная'])
 note('При запаздывании звука попробуй 4 или 5 блоков. Если слышны щелчки или пропуски, увеличь до 6 или 8.')
 note('Для смены озвучки и пропуска заставки на другом диске может потребоваться копия данных игры.')
 page('Графика')
 buttons=tk.Frame(box,bg='#18283c');buttons.pack(fill='x',pady=(0,5))
 def apply_profile(index):
  for key,val in preset(index).items():items[key].set(val)
 for index,name in enumerate(['Быстрый','Баланс','FSI','Текстуры','Арена']):
  ttk.Button(buttons,text=tr(name),command=lambda i=index:apply_profile(i)).grid(row=index//3,column=index%3,sticky='ew',padx=2,pady=2)
  buttons.columnconfigure(index%3,weight=1)
 row('gpu','Рендер Vulkan',profiles,profiles[4])
 items['scale']=tk.StringVar(value='1×')
 note('Масштаб рендера во всех профилях 1× (1280 × 720).')
 row('aa','Сглаживание',['FXAA','FXAA Extreme','Выкл.'],'Выкл.')
 row('af','Фильтрация',['16×','8×','4×','2×','По игре','Выкл.'],'4×')
 check('depth','Округлять глубину Float24 (эксперимент)',False)
 check('dither','Дизеринг градиентов',False)
 check('full','Полный экран без генерации кадров',False)
 note('Выбор профиля сохраняет частоту кадров. Исправление полос включается на вкладке «Текстуры».')
 page('Текстуры')
 check('arena_alpha','Vulkan · исправить полосы на арене (альфа-тест)',True)
 row('read','Чтение с GPU',['По профилю','Полное','Быстрое','По запросу','Выкл.'],'Полное')
 row('export','Запись из шейдеров',['По профилю','Синхронная','Отложенная'],'Синхронная')
 row('cache','Кэш текстур',['384 / 768 МБ','512 / 1024 МБ','768 / 1536 МБ'],'768 / 1536 МБ')
 check('async','Фоновая компиляция шейдеров',True)
 check('separate','Отдельный кэш шейдеров для FBO и FSI',True)
 note('Полное чтение и синхронная запись не используют данные предыдущего кадра. Они могут снизить FPS.')
 note('При отключённой фоновой компиляции первый показ эффекта может вызвать короткую паузу. Отдельный кэш создаётся без удаления старых файлов.')
 note('Размеры кэша текстур — мягкий и жёсткий лимиты видеопамяти. Увеличение лимитов не повышает качество текстур.')
 page('Кадры')

 row('clean','Шумоподавление',['Выкл.','Мягкое','Среднее','Сильное','Арена · полосы'],'Выкл.')
 check('native','Фильтры без генерации в оконном режиме',False)
 row('sharp','Резкость',['0','20','40','60','80'],'20')
 note('«Арена · полосы» сглаживает рябь, но может смягчить детали. Для сравнения с исходным кадром нажми F8 в окне игры, когда фильтры включены.')
 check('meter','Показывать счётчик кадров',True)
 check('sync','Синхронизация виртуальной консоли',True)
 note('Выше 30 FPS промежуточные кадры строятся по движению в окне игры. Скорость симуляции остаётся штатной. В режиме генерации включены окно и синхронизация.')
 note('Возможны задержка примерно на кадр и искажения на быстрых поворотах. Число выводов включает повторные кадры. Для отключения выбери 30 FPS на вкладке «Игра».')
 page('Управление')
 desc=note('')
 def update(*_):
  i=pads.index(items['pad'].get());v=layouts[i]
  names=['Подтвердить','Назад','Y','X','Пауза','Пропустить','Левый стик','Правый стик','Триггеры','Бамперы']
  desc.config(text='\n'.join(f'{tr(name)}    ·    {tr(key)}' for name,key in zip(names,v)))
 items['pad'].trace_add('write',update);update()
 note('Клавиатура: стрелки — крестовина, F и R — нажатия стиков. Для PlayStation используется SDL. При нескольких геймпадах первым подключи нужный.')
 return items
def metrics(path,state):
 try:
  with path.open('rb') as f:
   f.seek(state.get('pos',0));data=f.read();state['pos']=f.tell()
  data=state.get('tail',b'')+data
  lines=data.split(b'\n');state['tail']=lines.pop()
  for ts,n in re.findall(rb'Vulkan swap totals: host_ns=(\d+).*? requests=(\d+)',b'\n'.join(lines)):
   t=int(ts);n=int(n)
   if t>state.get('t',t):state['fps']=(n-state['n'])*1e9/(t-state['t'])
   state.update(t=t,n=n)
 except OSError:pass
 return state.get('fps',0)
def main():
 ct.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Bakugan.BattleBrawlers.PC')
 global lang
 app=tk.Tk();app.title('Bakugan   /   Battle Brawlers');app.resizable(False,False)
 icon=str(Path(__file__).resolve().with_name('Bakugan.ico'))
 app.iconbitmap(default=icon)
 app.iconbitmap(icon)
 bg='#101b2c';accent='#69deea';app.configure(bg=bg)
 tk.Label(app,text='BAKUGAN     /     BATTLE BRAWLERS',font=('Segoe UI',16,'bold'),bg=bg,fg=accent).pack(anchor='w',padx=22,pady=(8,2))
 prefs=json.loads(config.read_text(encoding='utf8')) if config.exists() else {}
 lang=prefs.get('language','English')
 header=tk.Frame(app,bg=bg);header.pack(fill='x',padx=22,pady=2)
 language=tk.StringVar(value=lang)
 tk.Label(header,text=tr('Language / Язык'),fg='white',bg=bg).pack(side='left')
 selector=ttk.Combobox(header,values=['English','Русский'],textvariable=language,state='readonly',width=12)
 selector.pack(side='right')
 items=settings(app,prefs)
 items['language']=language
 items['folder']=tk.StringVar(value=prefs.get('folder',''))
 def switch(_):
  config.write_text(json.dumps({k:v.get() for k,v in items.items()},ensure_ascii=False),encoding='utf8')
  app.restart=True
  app.destroy()
 selector.bind('<<ComboboxSelected>>',switch)
 def msg(en,ru):return en if lang=='English' else ru
 def browse(iso=False):
  if iso:
   path=filedialog.askopenfilename(parent=app,title=msg('Select Xbox 360 ISO','Выбери ISO Xbox 360'),filetypes=[('Xbox 360 ISO','*.iso')])
  else:
   path=filedialog.askdirectory(parent=app,title=tr('Выбери папку с default.xex и media'))
  if path:
   items['folder'].set(path)
   saved.config(text=Path(path).name[:47])
 ttk.Button(header,text='ISO…',command=lambda:browse(True),width=7).pack(side='left',padx=6)
 ttk.Button(header,text=tr('Папка игры'),command=browse).pack(side='left')
 def prepare(source):
  state={'percent':-1}
  def worker():
   try:
    if not bb.exists():install(root,package)
    import game_files
    if source.is_file():
     state['percent']=0
     path=disc.extract(source,root,game_files,lambda pct:state.update(percent=pct))
    else:path=source
    result=game_files.inspect(path)
    if result!='ok':raise ValueError(result)
    state['path']=path
   except Exception as exc:state['error']=str(exc)
  dialog=tk.Toplevel(app)
  dialog.title('BB Recomp')
  dialog.transient(app)
  dialog.protocol('WM_DELETE_WINDOW',lambda:None)
  status=ttk.Label(dialog,padding=18)
  status.pack()
  bar=ttk.Progressbar(dialog,length=320)
  bar.pack(padx=18,pady=14)
  dialog.grab_set()
  thread=threading.Thread(target=worker)
  thread.start()
  def tick():
   if not thread.is_alive():
    dialog.destroy()
    return
   pct=state['percent']
   status.config(text=msg('Preparing BB Recomp…','Подготовка BB Recomp…') if pct<0 else msg('Importing ISO','Распаковка ISO')+f'  {pct}%')
   bar['value']=max(0,pct)
   dialog.after(100,tick)
  dialog.after(1,tick)
  app.wait_window(dialog)
  if 'error' in state:
   errors={
    'iso':msg('Invalid or unreadable Xbox 360 XDVDFS image.','Не удалось прочитать образ Xbox 360 XDVDFS.'),
    'unsupported':msg('Unsupported default.xex revision. BB Recomp requires a matching Xbox 360 release.','Несовместимая версия default.xex. Нужна поддерживаемая редакция игры Xbox 360.'),
    'missing':msg('Missing default.xex or media. Use ISO… to select an image directly.','Нет default.xex или media. Для выбора образа нажми ISO…'),
    'space':msg('Insufficient free space on the system drive.','Недостаточно места на системном диске.'),
    'cache':msg('Damaged ISO cache in BB-Arena/Images.','Повреждён кэш ISO в BB-Arena/Images.')}
   messagebox.showerror('BB Recomp',errors.get(state['error'],state['error']))
  return state.get('path')
 def save():
  data={k:v.get() for k,v in items.items()}
  config.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
  saved.config(text=tr('Сохранено. Изменения вступят в силу при запуске.'))
 def play():
  s={k:v.get() for k,v in items.items()}
  if finder_running():
   messagebox.showinfo('Bakugan',tr('Сохрани прогресс и закрой предыдущую игру.'));return
  global game
  if (s['fps']=='60' or (s['native'] and not s['full'])) and not (package/'effects/Scripts/python.exe').exists():
   messagebox.showinfo('Bakugan',tr('Для фильтров и 60 FPS запусти Install-Effects.cmd или выбери 30 FPS.'));return
  source=Path(s['folder'])
  if not s['folder'] or not source.exists():
   browse(True)
   s['folder']=items['folder'].get()
   if not s['folder'] or not Path(s['folder']).exists():return
   source=Path(s['folder'])
  if source.is_dir() and not (source/'default.xex').is_file():
   images=list(source.glob('*.iso'))
   if len(images)==1:
    source=images[0]
    items['folder'].set(str(source))
    s['folder']=str(source)
  game=prepare(source.resolve())
  if not game:return
  i=pads.index(s['pad']);s['keys']=i==0
  config.write_text(json.dumps(s,ensure_ascii=False),encoding='utf8')
  app.withdraw()
  def panel(size):
   w=tk.Toplevel(app,bg='#081829');w.withdraw();w.overrideredirect(True);w.attributes('-topmost',True)
   l=tk.Label(w,bg='#081829',fg='white',font=('Segoe UI',size,'bold'),padx=12,pady=6);l.pack()
   w.update_idletasks();hw=u.GetParent(w.winfo_id())
   u.SetWindowLongW(hw,-20,u.GetWindowLongW(hw,-20)|0x080000a0)
   return w,l,hw
  def show(panel,text,x,y,width,bottom=False):
   win,l,hw=panel
   if not text:u.ShowWindow(hw,0);return
   if l.cget('text')!=text or int(l.cget('wraplength'))!=width:
    l.configure(text=text,wraplength=width);win.update_idletasks()
   w=l.winfo_reqwidth();ht=l.winfo_reqheight()
   if not u.IsWindowVisible(hw):u.ShowWindow(hw,4)
   u.SetWindowPos(hw,ct.c_void_p(-1),int(x-w/2),int(y-ht if bottom else y),w,ht,0x0050)
  caption=panel(14);keys=panel(10);meter=panel(10)
  threading.Thread(target=run,args=(s,),daemon=True).start()
  h=0;line='';tip=hint({},i);gen=None;state={};started=time.time()
  def poll():
   nonlocal h,line,tip,gen,started
   while not display.empty():
    line=display.get()
    if line is None:
     messagebox.showerror('Bakugan',tr('Ошибка запуска. Подробности в start-error.log'));line=''
   if stop.is_set():
    if gen and gen.poll() is None:gen.terminate()
    app.destroy();return
   if pid and not h:
    h=finder()
    if h:
     if s['fps']=='60' or (s['native'] and not s['full']):
      started=time.time()
      with (root/'frames.log').open('w') as log:
       gen=subprocess.Popen([str(package/'effects/Scripts/python.exe'),'-X','utf8',str(package/'frames.py'),str(h),('60' if s['fps']=='60' else '0'),str(int(s['sharp'])/100),'0',str([0,.36,.68,.94,1.0][['Выкл.','Мягкое','Среднее','Сильное','Арена · полосы'].index(s['clean'])])],stdout=log,stderr=subprocess.STDOUT,creationflags=0x08000000)
   while not hints.empty():tip=hint(hints.get(),i)
   if h and u.GetForegroundWindow()==h and not u.IsIconic(h):
    r=(ct.c_long*4)();u.GetClientRect(h,r);u.ClientToScreen(h,r);x,y,w,ht=r
    show(caption,line,x+w/2,y+ht-42,int(w*.78),True)
    show(keys,tip if s['tips'] else '',x+w/2,y+ht-5,int(w*.94),True)
    if s['meter']:
     fps=metrics(runtime,state)
     msg=f'Игра  {fps:.0f} FPS' if fps else 'Замер FPS…'
     if gen:
      f=root/'frames.json'
      try:
       stamp=f.stat().st_mtime
       if stamp>=started and (time.time()-stamp<2.5 or s['fps']!='60' or json.loads(f.read_text()).get('bypass')):
        status=json.loads(f.read_text())
        if status.get('bypass'):msg+='   Без фильтра'
        elif s['fps']!='60':msg+='   Фильтр'
        else:msg+=f"    Вывод  {status['output']:.0f}" 
       else:msg+='    Вывод  —'
      except (ValueError,OSError):pass
      if gen.poll()!=None:msg+='    Фильтры выкл.'
     if lang=='English':
      for key in EN:
       if key.startswith(('   ','Игра  ','Замер FPS')):msg=msg.replace(key,EN[key])
     show(meter,msg,x+158,y+5,306)
   else:
    for p in (caption,keys,meter):u.ShowWindow(p[2],0)
   app.after(120,poll)
  poll()
 credits=tk.Frame(app,bg=bg)
 credits.pack(pady=(4,0))
 tk.Label(credits,text=msg('Project author','Автор проекта')+'  ·  realcool228',font=('Segoe UI',10,'bold'),fg=accent,bg=bg).pack()
 tk.Label(credits,text=msg('PC port · BB Recomp by RealAmethyst & contributors','ПК-порт · BB Recomp — RealAmethyst и участники проекта'),font=('Segoe UI',9),fg='#c3d6e8',bg=bg).pack()
 tk.Label(credits,text=msg('Recompiler · ReXGlue by Tom Clay & contributors','Рекомпилятор · ReXGlue — Tom Clay и участники проекта'),font=('Segoe UI',9),fg='#c3d6e8',bg=bg).pack()
 saved=tk.Label(app,text=tr('Настройки применяются при следующем запуске.'),bg=bg,fg=accent)
 saved.pack()
 footer=tk.Frame(app,bg=bg);footer.pack(fill='x',padx=22,pady=6)
 ttk.Button(footer,text=tr('Сохранить настройки'),command=save).pack(side='left',padx=(0,12))
 tk.Button(footer,text=tr('ИГРАТЬ'),command=play,font=('Segoe UI',12,'bold'),bg=accent,fg=bg,relief='flat',pady=8).pack(side='right',fill='x',expand=True)
 def report_error(exc,val,tb):
  (root/'start-error.log').write_text(''.join(traceback.format_exception(exc,val,tb)),encoding='utf8')
  messagebox.showerror('BB Arena',str(val))
 app.report_callback_exception=report_error
 app.bind('<F5>',lambda e:play() if app.state()=='normal' else None)
 app.mainloop()
 return getattr(app,'restart',False)
lang='English'
def tr(t):
 return EN.get(t,t) if lang=='English' else t
from strings import EN
if __name__=='__main__':
 while main():pass






