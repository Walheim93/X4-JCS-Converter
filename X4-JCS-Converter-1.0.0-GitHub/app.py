import queue, threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
import repairs, vrofix
import patch, ships, skyline, language
from language import tr
from steam import locate, display_path

def confirm(parent,title,question,path,hint,action='OK'):
    title,question,hint,action=map(tr,(title,question,hint,action))
    dialog=tk.Toplevel(parent)
    dialog.withdraw()
    dialog.transient(parent)
    dialog.title(title)
    dialog.resizable(False,False)
    body=ttk.Frame(dialog,padding=(20,16))
    body.pack()
    width=min(530,parent.winfo_width()-80)
    ttk.Label(body,text=question,font=('Segoe UI',11,'bold'),wraplength=width).pack(anchor='w')
    if len(str(path).splitlines())>5 or len(str(path))>330:
        listing=ScrolledText(body,height=6,width=52,wrap='char',font=('Segoe UI',10),
                             bg='#e2f2ef',fg='#07594f',bd=0,padx=10,pady=7)
        listing.insert('1.0',str(path))
        listing.configure(state='disabled')
        listing.pack(fill='x',pady=10)
    else:
        tk.Label(body,text=str(path),font=('Segoe UI',10),fg='#07594f',bg='#e2f2ef',
                 wraplength=width-20,justify='left',anchor='w',padx=10,pady=7).pack(fill='x',pady=10)
    ttk.Label(body,text=hint,wraplength=width,justify='left').pack(anchor='w')
    row=ttk.Frame(body)
    row.pack(anchor='e',pady=(16,0))
    result=False
    def accept():
        nonlocal result
        result=True
        dialog.destroy()
    ok=ttk.Button(row,text=action,command=accept)
    ok.pack(side='left',padx=(0,8))
    cancel=ttk.Button(row,text=tr('Abbrechen'),command=dialog.destroy)
    cancel.pack(side='left')
    dialog.bind('<Escape>',lambda e:dialog.destroy())
    dialog.bind('<Return>',lambda e:dialog.destroy() if dialog.focus_get()==cancel else accept())
    dialog.update_idletasks()
    x=parent.winfo_rootx()+(parent.winfo_width()-dialog.winfo_reqwidth())//2
    y=parent.winfo_rooty()+(parent.winfo_height()-dialog.winfo_reqheight())//2
    dialog.geometry(f'+{x}+{y}')
    dialog.deiconify()
    dialog.lift(parent)
    dialog.grab_set()
    (ok if action=='OK' else cancel).focus_set()
    parent.wait_window(dialog)
    return result

class Tooltip:
    def __init__(self, button, text):
        self.button=button
        self.text=text
        self.timer=self.popup=None
        button.bind('<Enter>',self.schedule,add='+')
        for seq in ('<Leave>','<ButtonPress>','<Unmap>','<Destroy>'):
            button.bind(seq,self.hide,add='+')

    def schedule(self,event):
        self.hide()
        self.timer=self.button.after(450,self.show)

    def show(self):
        self.timer=None
        b=self.button
        tip=self.popup=tk.Toplevel(b)
        tip.withdraw()
        tip.overrideredirect(True)
        key='#ff00ff'
        bg='#24505b'
        tip.configure(bg=key)
        if tip.tk.call('tk','windowingsystem')=='win32':
            tip.attributes('-transparentcolor',key)
        else:
            key=bg
        c=tk.Canvas(tip,bg=key,highlightthickness=0,bd=0)
        c.pack()
        label=c.create_text(6,4,text=self.text,anchor='nw',fill='white',font=('Segoe UI',9))
        _,_,right,bottom=c.bbox(label)
        w,h=right+6,bottom+4
        c.configure(width=w,height=h)
        r=9
        c.create_rectangle(r,0,w-r,h,fill=bg,outline='')
        c.create_rectangle(0,r,w,h-r,fill=bg,outline='')
        for left in (0,w-2*r):
            for top in (0,h-2*r):
                c.create_oval(left,top,left+2*r,top+2*r,fill=bg,outline='')
        c.tag_raise(label)
        tip.update_idletasks()
        x=b.winfo_rootx()
        y=b.winfo_rooty()+b.winfo_height()+5
        tip.geometry(f'+{x}+{y}')
        tip.deiconify()

    def hide(self,event=None):
        if self.timer: self.button.after_cancel(self.timer)
        if self.popup: self.popup.destroy()
        self.timer=self.popup=None


TITLE='X4: Foundations / JCS Converter - 9.x / 1.0.0'

class Header(tk.Canvas):
    def __init__(self,parent):
        super().__init__(parent,height=86,highlightthickness=0,bd=0,bg='#010712')
        self.space=tk.PhotoImage(master=self,data=skyline.banner(),format='PPM')
        self.small=self.space.subsample(2)
        self.sky=self.create_image(0,43,anchor='w',image=self.small)
        self.create_text(21,44,text=TITLE,font=('Segoe UI',-22,'bold'),fill='#03101f',anchor='w')
        self.create_text(20,43,text=TITLE,font=('Segoe UI',-22,'bold'),fill='white',anchor='w')
        for tag,offset,color in [('shadow',1,'#03101f'),('author',0,'#e3f8ff')]:
            self.create_text(0,79+offset,text='walheim93',font=('Segoe UI',-13),
                             fill=color,anchor='se',tags=tag)
        self.bind('<Configure>',self.resize)

    def resize(self,event):
        w=event.width
        img=self.small if w<=self.small.width() else self.space
        self.itemconfigure(self.sky,image=img)
        self.coords(self.sky,round(.69*(w-img.width())),43)
        self.coords('shadow',w-11,event.height-6)
        self.coords('author',w-12,event.height-7)

class Checks(ttk.Frame):
    blocked=frozenset()
    scanning=False
    def __init__(self,parent,title,changed,preview=None):
        super().__init__(parent)
        self.changed=changed
        self.preview=preview
        self.title=title
        self.locked=False
        self.checked=set()
        self.rows=[]
        self.caption=ttk.Label(self,font=('Segoe UI',10,'bold'))
        self.caption.pack(anchor='w')
        line=ttk.Frame(self)
        line.pack(fill='x',pady=4)
        for label,value in [('Alle auswählen',True),('Alle abwählen',False)]:
            ttk.Button(line,text=label,command=lambda v=value:self.all(v)).pack(side='left',padx=2)
        self.scroll=scroll=ttk.Scrollbar(self)
        scroll.pack(side='right',fill='y')
        size=min((20,24,30,40),key=lambda n:abs(n-self.winfo_fpixels('15p')))
        self.icons=[tk.PhotoImage(master=self,file=str(Path(__file__).with_name(f'check{size}_{n}.png'))) for n in (0,1)]
        style=ttk.Style(self)
        style.configure('Checks.Treeview',rowheight=round(size*1.6),font=('Segoe UI',10))
        style.map('Checks.Treeview',background=[('selected','#dcefea')],foreground=[('selected','#102f37')])
        self.box=ttk.Treeview(self,show='tree',height=6,selectmode='browse',
                              style='Checks.Treeview',yscrollcommand=scroll.set)
        self.box.column('#0',width=160,minwidth=60)
        self.badges={}
        self.redraw=None
        if preview:
            self.badge_icons={name:tk.PhotoImage(master=self,file=str(Path(__file__).with_name(f'{name}{size}.png')))
                              for name in ('installed','empty')}
            self.box.bind('<Return>',lambda e:self.inspect(int(self.box.focus() or 0)))
            self.box.configure(columns=('status',))
            self.box.column('status',width=size+16,minwidth=size+16,stretch=False)
            def sync(first,last):
                scroll.set(first,last)
                self.queue_badges()
            self.box.configure(yscrollcommand=sync)
            self.box.bind('<Configure>',self.queue_badges)
            self.box.bind('<<TreeviewSelect>>',self.queue_badges)
        scroll.configure(command=self.box.yview)
        self.box.pack(fill='both',expand=True)
        self.box.bind('<Button-1>',self.click)
        self.box.bind('<space>',lambda e:self.toggle(int(self.box.focus() or 0)))
        self.set([],set())

    def set_badges(self,states):
        self.blocked={key for key,state in states.items() if state=='empty'}
        self.scanning=False
        if self.checked & self.blocked:
            self.checked.difference_update(self.blocked)
            self.paint()
            self.changed()
        for badge in self.badges.values(): badge.destroy()
        self.badges={}
        for i,(key,_) in enumerate(self.rows):
            if key not in states: continue
            badge=tk.Label(self.box,image=self.badge_icons[states[key]],bd=0,highlightthickness=0,padx=0,pady=0)
            badge.bind('<Button-1>',lambda e,n=i:self.inspect(n))
            self.badges[str(i)]=badge
        self.queue_badges()

    def queue_badges(self,event=None):
        if not self.redraw:
            self.redraw=self.after_idle(self.align_badges)

    def align_badges(self):
        self.redraw=None
        selected=self.box.selection()
        for row,badge in self.badges.items():
            rect=self.box.bbox(row,'status') if self.box.exists(row) else ()
            if not rect:
                badge.place_forget()
                continue
            x,y,w,h=rect
            badge.configure(bg='#dcefea' if row in selected else 'white')
            badge.place(x=x+w//2,y=y+h//2,anchor='center')

    def click(self,event):
        row=self.box.identify_row(event.y)
        if not row or int(row)>=len(self.rows):
            self.dismiss()
            return 'break'
        if row:
            self.box.focus_set()
            if self.preview and self.box.identify_element(event.x,event.y).split('.')[-1]!='image':
                return self.inspect(int(row))
            self.toggle(int(row))
        return 'break'

    def inspect(self,i):
        if not self.locked and 0<=i<len(self.rows):
            self.box.focus_set()
            self.box.focus(str(i))
            self.box.selection_set(str(i))
            self.preview(self.rows[i][0])
        return 'break'

    def toggle(self,i):
        if self.locked or self.scanning: return 'break'
        if 0<=i<len(self.rows):
            if self.rows[i][0] in self.blocked: return "break"
            self.checked.symmetric_difference_update({self.rows[i][0]})
            self.paint(i)
            self.changed()
        return 'break'

    def set(self,rows,selected):
        self.rows=rows
        self.checked=(set(selected)&{k for k,_ in rows})-self.blocked
        self.paint()

    def all(self,on):
        if self.locked or self.scanning: return
        self.checked={k for k,_ in self.rows if k not in self.blocked} if on else set()
        self.paint()
        self.changed()

    def paint(self,index=None):
        focus=self.box.focus()
        if index is None:
            top=self.box.yview()[0]
            self.box.delete(*self.box.get_children())
            for i,(k,name) in enumerate(self.rows):
                self.box.insert('','end',iid=str(i),text='  '+(name if self.preview else tr(name)),image=self.icons[k in self.checked])
            if self.rows:
                self.box.focus(focus if focus and self.box.exists(focus) else '0')
                self.box.yview_moveto(top)
        else:
            row=str(index)
            self.box.item(row,image=self.icons[self.rows[index][0] in self.checked])
            self.box.focus(row)
            self.box.selection_set(row)
            self.box.see(row)
        self.caption.configure(text=f'{tr(self.title)}   {len(self.checked)} / {len(self.rows)}')

def catalog_rows(groups,names):
    order=sorted(groups,key=lambda k:(names[k].startswith('Zubehör'),names[k],k))
    return [(k,f'{ships.sized_name(names[k],k)}  ·  {len(groups[k])}') for k in order]

class Window:
    def __init__(self,w):
        self.w=w
        self.busy=False
        self.q=queue.Queue()
        self.pending=None
        self.preview_id=0
        self.scan_id=0
        self.groups={}
        self.names={}
        self.off=set()
        self.ready=False
        w.title(TITLE)
        self.whale_icons=[tk.PhotoImage(master=w,file=str(Path(__file__).with_name(f'whale{size}.png')))
                          for size in (64,48,40,32,24,20,16)]
        w.iconphoto(True,*self.whale_icons)
        w.geometry('1000x800')
        w.minsize(820,610)
        w.configure(bg='#112439')
        Header(w).pack(fill='x')
        body=ttk.Frame(w,padding=(18,10))
        body.pack(fill='both',expand=True)
        body.columnconfigure(0,weight=2,uniform='panels')
        body.columnconfigure(1,weight=3,uniform='panels')
        body.rowconfigure(1,weight=2)
        body.rowconfigure(7,weight=3)
        head=ttk.Frame(body)
        head.grid(row=0,columnspan=2,sticky='ew',pady=(0,8))
        self.folder=tk.StringVar()
        ttk.Entry(head,textvariable=self.folder,state='readonly').pack(side='left',fill='x',expand=True)
        ttk.Button(head,text='Ordner wählen …',command=self.choose).pack(side='left',padx=6)
        ttk.Button(head,text='Aktualisieren',command=self.reload).pack(side='left')
        self.lang_button=ttk.Combobox(head,values=tuple(language.options.values()),state='readonly',width=13)
        self.lang_button.bind('<<ComboboxSelected>>',self.switch_language)
        self.lang_button.pack(side='right',padx=(6,0))
        w.bind('<F5>',lambda e:self.reload())
        self.mods=Checks(body,'Mods',self.changed,preview=self.preview_mod)
        self.mods.grid(row=1,column=0,sticky='nsew',padx=(0,10))
        self.parts=Checks(body,'Schiffe und Zubehör',self.select)
        self.preview_data=None
        self.preview_rows=[]
        self.parts.box.tag_configure('preview_item',background='#f0f8f7',foreground='#285957')
        self.parts.dismiss=self.dismiss_preview
        self.mods.dismiss=self.dismiss_preview
        w.bind('<Button-1>',self.dismiss_preview,add='+')
        w.bind('<Escape>',lambda e:self.dismiss_preview())
        self.parts.grid(row=1,column=1,sticky='nsew')
        buttons=ttk.Frame(body)
        buttons.grid(row=3,columnspan=2,sticky='ew',pady=(12,0))
        self.actions=[]
        for title,flag in [('Auswahl prüfen',False),('Patch erstellen und installieren',True)]:
            b=ttk.Button(buttons,text=title,command=lambda v=flag:self.start(v),state='disabled')
            b.pack(side='left',padx=(0,6))
            self.actions.append(b)
        self.fix_button=ttk.Button(buttons,text='Fehlerkorrektur',command=self.repair)
        self.fix_button.pack(side='left',padx=(0,6))
        ttk.Button(buttons,text='Protokoll speichern',command=self.save).pack(side='right')
        self.tip=Tooltip(self.actions[0],'Testet die Konvertierung ohne Installation.\nDie Originaldateien bleiben unverändert.')
        self.bar=ttk.Progressbar(body)
        self.bar.grid(row=5,columnspan=2,sticky='ew',pady=(15,0))
        self.status=tk.StringVar()
        ttk.Label(body,textvariable=self.status,wraplength=760).grid(row=6,columnspan=2,sticky='w',pady=5)
        self.log=ScrolledText(body,height=7,font=('Consolas',10),bg='#112439',fg='#d6efef',bd=0,padx=10,pady=6,state='disabled')
        self.log.grid(row=7,columnspan=2,sticky='nsew')
        for tag,color in [('OK','#80e6b5'),('INFO','#97d4ff'),('ERROR','#ff9999'),('SKIP','#ff9999'),('EXCLUDED','#ffcf80'),('WARN','#ffcf80')]:
            self.log.tag_config(tag,foreground=color)
        self.log_lines=[]
        self.original_tip=self.tip.text
        self.translatable=[]
        def collect(widget):
            for child in widget.winfo_children():
                if isinstance(child,ttk.Button) and child is not self.lang_button:
                    self.translatable.append((child,child.cget('text')))
                collect(child)
        collect(body)
        self.apply_language()
        w.protocol('WM_DELETE_WINDOW',self.close)
        w.after(60,self.poll)
        w.after(60,self.reload)

    def apply_language(self):
        for widget,label in self.translatable: widget.configure(text=tr(label))
        self.lang_button.set(language.options[language.current])
        self.tip.text=tr(self.original_tip)
        self.mods.paint()
        self.mods.queue_badges()
        self.parts.paint()
        self.log.configure(state='normal')
        self.log.delete('1.0','end')
        self.show(self.log_lines.copy(),remember=False)

    def switch_language(self,event=None):
        index=self.lang_button.current()
        if self.busy or index<0: return
        code=tuple(language.options)[index]
        if code==language.current: return
        language.current=code
        self.dismiss_preview()
        self.apply_language()
        if self.mods.rows: self.changed()
        elif hasattr(self,'last_status'): self.set_status(self.last_status)

    def set_status(self,text):
        self.last_status=text
        self.status.set(tr(text))

    def close(self):
        if self.busy: messagebox.showinfo(tr('Konvertierung'),tr('Bitte warte bis zum Abschluss.'))
        else: self.w.destroy()

    def save(self):
        path=filedialog.asksaveasfilename(defaultextension='.txt',initialfile='JCS-Log.txt',filetypes=[('Text','*.txt')])
        if path:
            try: Path(path).write_text(self.log.get('1.0','end'),encoding='utf-8')
            except OSError as e: messagebox.showerror(tr('Protokoll'),tr(str(e)))

    def choose(self):
        if self.busy: return
        path=filedialog.askdirectory(mustexist=True)
        if path:
            self.folder.set(path)
            self.off.clear()
            self.mods.set([],set())
            self.reload()

    def reload(self):
        if self.busy: return
        if not self.folder.get(): self.folder.set(locate())
        if not self.folder.get():
            self.set_status('Bitte „Ordner wählen“ anklicken und extensions auswählen.')
            return
        self.folder.set(display_path(self.folder.get()))
        try: mods=patch.discover(self.folder.get())
        except OSError as e:
            mods=[]
            messagebox.showerror(tr('Lesefehler'),tr(str(e)))
        selected=self.mods.checked
        self.mods.blocked=set()
        self.mods.set([(m,m.name) for m in mods],selected)
        self.mods.set_badges({})
        self.scan_badges()
        self.changed()

    def scan_badges(self):
        self.mods.scanning=True
        self.scan_id+=1
        token=self.scan_id
        mods=[m for m,_ in self.mods.rows]
        def scan():
            self.q.put(('badges',(token,patch.badge_states(mods))))
            old=[]
            for m in mods:
                try:
                    if repairs.legacy(m): old.append(m.name)
                except (OSError,ValueError):
                    continue
            self.q.put(('old_weapons',(token,old)))
        threading.Thread(target=scan,daemon=True).start()

    def dismiss_preview(self,event=None):
        if event is not None and (event.widget in self.mods.badges.values()
                                  or event.widget is self.parts.scroll):
            return
        self.preview_id+=1
        self.preview_data=None
        box=self.parts.box
        if self.preview_rows:
            visible=[row for row in self.preview_rows if box.exists(row)]
            if visible: box.delete(*visible)
            if self.parts.rows and box.exists('0'):
                box.yview_moveto(self.preview_top)
                if not box.focus(): box.focus('0')
            self.preview_rows=[]

    def draw_preview(self):
        if not self.preview_data: return
        mod,items=self.preview_data
        if mod in self.mods.checked or not items: return
        box=self.parts.box
        self.preview_top=box.yview()[0]
        self.preview_rows=[]
        for i,label in enumerate(items):
            row=str(len(self.parts.rows)+i)
            box.insert('','end',iid=row,text='  '+tr(label),tags=('preview_item',))
            self.preview_rows.append(row)
        if not box.bbox(self.preview_rows[-1]):
            box.yview_moveto(len(self.parts.rows) / (len(self.parts.rows)+len(self.preview_rows)))

    def preview_mod(self,mod):
        self.dismiss_preview()
        token=self.preview_id
        def read():
            items=[]
            try:
                notes=[]
                groups,names,warnings=ships.catalog([mod],notes,items)
                if groups: items=[label for _,label in catalog_rows(groups,names)]
                lines=['INFO '+n for n in notes]+['WARN '+n for n in warnings]
            except Exception as e:
                lines=['WARN '+str(e)]
            self.q.put(('preview',(token,lines,mod,items)))
        threading.Thread(target=read,daemon=True).start()

    def changed(self):
        self.dismiss_preview()
        if self.pending: self.w.after_cancel(self.pending)
        self.ready=False
        self.groups={}
        if not self.mods.checked: self.off.clear()
        self.parts.set([],set())
        self.enable()
        self.bar['value']=0
        self.set_status('Lese Schiffsdaten …' if self.mods.checked else 'Mods auswählen.')
        self.pending=self.w.after(220,self.index)

    def index(self):
        self.pending=None
        if not self.mods.checked: return
        if self.mods.scanning:
            self.pending=self.w.after(100,self.index)
            return
        self.lock()
        mods=sorted(self.mods.checked)
        def read():
            try:
                notes=[]
                self.q.put(('index',(*ships.catalog(mods,notes),notes)))
            except Exception as e: self.q.put(('fail',str(e)))
        threading.Thread(target=read).start()

    def lock(self):
        self.busy=True
        self.lang_button.configure(state="disabled")
        self.enable()
        self.mods.locked=self.parts.locked=True
        self.w.configure(cursor='watch')

    def unlock(self):
        self.lang_button.configure(state="readonly")
        self.busy=False
        self.mods.locked=self.parts.locked=False
        self.w.configure(cursor='')
        self.enable()

    def repair(self):
        if self.busy:
            return
        mods = repairs.candidates([m for m,_ in self.mods.rows])
        title = tr('Fehlerkorrektur')
        if not mods:
            messagebox.showinfo(title,tr('Zuerst den normalen Patch für die RoR-Hauptmod installieren.'),parent=self.w)
            return
        dialog = tk.Toplevel(self.w)
        dialog.withdraw()
        dialog.transient(self.w)
        dialog.title(title)
        dialog.resizable(False,False)
        body=ttk.Frame(dialog,padding=18)
        body.pack()
        ttk.Label(body,text=title,font=('Segoe UI',12,'bold')).pack(anchor='w')
        choice=ttk.Combobox(body,values=[m.name for m in mods],state='readonly',width=40)
        choice.current(0)
        choice.pack(fill='x',pady=10)
        checked=tk.BooleanVar(dialog,False)
        box=ttk.Checkbutton(body,text='nocollision  ·  BSGM (Battlestar Main Battery)',variable=checked)
        box.pack(anchor='w')
        def explain(key):
            ttk.Label(body,text=tr(key),wraplength=430,justify='left').pack(anchor='w',pady=(4,10),padx=(20,0))
        explain('Nur wenn du dich nach dem Aufstehen mit ausgerüsteter BSGM nicht bewegen oder umsehen kannst.')
        vro=tk.BooleanVar(dialog,False)
        vro_box=ttk.Checkbutton(body,text='RoR VRO 2.33 + VRO 5.02',variable=vro)
        vro_box.pack(anchor='w')
        explain('Wenn X4 mit RoR VRO und VRO beim Start im Ladebildschirm hängen bleibt. Die Schiffsbalance kann von der ursprünglichen Mod abweichen.')
        available=set()
        for mod in mods:
            try:
                vrofix.sources(mod)
                available.add(mod)
            except (OSError,ValueError):
                pass
        dest=ttk.Label(body,wraplength=430,foreground='#07594f')
        dest.pack(anchor='w',pady=10)
        row=ttk.Frame(body)
        row.pack(anchor='e')
        def apply():
            mod=mods[choice.current()]
            jobs=[]
            if checked.get(): jobs.append((repairs.ID,repairs.install))
            if mod in available and vro.get(): jobs.append((vrofix.ID,vrofix.install))
            if not jobs: return
            results=[]
            for key,install in jobs:
                try:
                    path=install(mod)
                except FileExistsError as exc:
                    results.append(tr('Ordner bereits vorhanden. Keine Änderung.')+'\n'+str(exc))
                except Exception as exc:
                    results.append('ERROR '+key+' · '+tr(str(exc)))
                else:
                    results.append('OK '+str(path))
                    if key==vrofix.ID:
                        results.append(tr('ror_vro gelöscht.'))
                        self.w.after_idle(self.reload)
            dialog.destroy()
            self.show(results)
            failed=any(x.startswith('ERROR') for x in results)
            status='Installation fehlgeschlagen.' if failed else 'Korrektur installiert. Bitte im X4-Erweiterungsmenü aktivieren.'
            if not failed and not any(x.startswith('OK') for x in results):
                status='Ordner bereits vorhanden. Keine Änderung.'
            self.set_status(status)
            notify=messagebox.showerror if failed else messagebox.showinfo
            notify(title,tr(status)+'\n\n'+'\n'.join(results),parent=self.w)
        ok=ttk.Button(row,text=tr('Korrektur installieren'),command=apply,state='disabled')
        ok.pack(side='left',padx=(0,8))
        ttk.Button(row,text=tr('Abbrechen'),command=dialog.destroy).pack(side='left')
        def update(event=None):
            m=mods[choice.current()]
            if m not in available: vro.set(False)
            vro_box.configure(state='normal' if m in available else 'disabled')
            paths=[]
            if checked.get(): paths.append(str(m.parent/repairs.ID))
            if m in available and vro.get():
                paths.append(str(m.parent/vrofix.ID))
                paths.append(tr('Nach erfolgreicher Prüfung wird der Ordner ror_vro endgültig gelöscht.'))
            dest.configure(text='\n'.join(paths) if paths else str(m.parent))
            ok.configure(state='normal' if paths else 'disabled')
            dialog.update_idletasks()
            dialog.geometry('')
        box.configure(command=update)
        vro_box.configure(command=update)
        choice.bind('<<ComboboxSelected>>',update)
        update()
        dialog.bind('<Escape>',lambda e:dialog.destroy())
        dialog.update_idletasks()
        x=self.w.winfo_rootx()+(self.w.winfo_width()-dialog.winfo_reqwidth())//2
        y=self.w.winfo_rooty()+(self.w.winfo_height()-dialog.winfo_reqheight())//2
        dialog.geometry(f'+{x}+{y}')
        dialog.deiconify()
        dialog.lift(self.w)
        dialog.grab_set()
        box.focus_set()
        self.w.wait_window(dialog)

    def enable(self):
        self.fix_button.configure(state='disabled' if self.busy else 'normal')
        for b in self.actions:
            b.configure(state='normal' if self.ready and self.parts.checked and not self.busy else 'disabled')

    def select(self,from_index=False):
        if not from_index: self.dismiss_preview()
        self.off.difference_update(self.groups)
        self.off.update(set(self.groups)-self.parts.checked)
        count=sum(len(self.groups[k]) for k in self.parts.checked)
        self.set_status(f'{count} Kollisionsdateien ausgewählt.' if self.groups else self.empty if self.ready else 'Mods auswählen.')
        self.enable()

    def show(self,lines,remember=True):
        if remember: self.log_lines.extend(lines)
        self.log.configure(state='normal')
        for s in lines: self.log.insert('end',tr(s)+'\n',s.partition(' ')[0])
        self.log.see('end')
        self.log.configure(state='disabled')

    def start(self,install):
        if not self.ready or self.busy or not self.parts.checked: return
        mods=sorted(self.mods.checked)
        owners={p:k for k,paths in self.groups.items() for p in paths}
        chosen={p for p,k in owners.items() if k in self.parts.checked}
        active=patch.active_mods(mods,chosen)
        targets=[patch.target([m]) for m in active]
        previous=()
        if install:
            multiple=len(targets)>1
            title=f'{len(targets)} Patches installieren' if multiple else 'Patch installieren'
            question='Jede Mod erhält einen eigenen Patch-Ordner' if multiple else 'Der Patch wird in diesem Ordner installiert'
            location=str(targets[0])
            if multiple:
                location=str(targets[0].parent)+'\n'+'\n'.join(p.name for p in targets)
            if not confirm(self.w,title,question,location,
                           'Schließe X4 vor der Installation.'):
                return
            try:
                previous=patch.installed(active)
            except Exception as e:
                messagebox.showwarning(tr('Installation angehalten'),tr(str(e)),parent=self.w)
                return
            if previous:
                hint='Die neuen Patches ersetzen die bisherige Auswahl. Die Original-Mods bleiben unverändert.'
                if any(p not in targets for p in previous):
                    hint+=' Alte Patch-Ordner werden durch einzelne Ordner je Mod ersetzt.'
                if not confirm(self.w,'Überschreiben','Bereits installierte Patches ersetzen?',
                               '\n'.join(p.name for p in previous),hint,'Überschreiben'):
                    self.set_status('Installation abgebrochen. Vorhandene Patches bleiben unverändert.')
                    return
        self.dismiss_preview()
        self.lock()
        self.log_lines.clear()
        self.log.configure(state='normal')
        self.log.delete('1.0','end')
        self.log.configure(state='disabled')
        self.bar['value']=0
        self.set_status('Konvertiere Auswahl …')
        labels=self.names.copy()
        hulls={k for k in self.groups if not self.names[k].startswith('Zubehör / Sonstiges')}
        summary=f'Mods: {len(mods)}   |   Schiffsgruppen: {len(self.parts.checked & hulls)}/{len(hulls)}   |   Zubehör: {len(self.parts.checked-hulls)}/{len(self.groups)-len(hulls)}   |   Dateien: {len(chosen)}/{len(owners)}   |   Abgewählt: {len(owners)-len(chosen)}'
        def worker():
            errors=set()
            stats=[0,0]
            def report(s):
                if s.startswith('OK '): stats[0]+=1
                if s.startswith('SKIP '):
                    stats[1]+=1
                    k=owners.get(s[5:].split(' | ')[0])
                    errors.add(labels.get(k,str(k)))
                self.q.put(('line',s))
            try:
                dest=patch.run(mods,install,report=report,progress=lambda i,n:self.q.put(('bar',100*i/n)),selection=chosen,inventory=owners,replace=previous)
                if install: self.q.put(('installed',None))
                status=f'{len(targets)} Patch{"es" if len(targets)>1 else ""} installiert. Aktivierung im X4-Erweiterungsmenü prüfen.' if install else 'Prüfung erfolgreich. Du kannst jetzt den Patch erstellen und installieren.'
                end=['OK '+('Installation abgeschlossen.' if install else status),'INFO '+('Ziele: '+', '.join(p.name for p in targets) if install else 'Probelauf abgeschlossen. Erst der Installationsbutton legt den Patch an.')]
            except Exception as e:
                status='Installation fehlgeschlagen.' if install else 'Prüfung fehlgeschlagen.'
                end=['ERROR '+status+' '+str(e)]
                if errors:
                    end+=['ERROR Betroffen: '+', '.join(sorted(errors)),'WARN Dateien prüfen oder betroffene Gruppen abwählen und erneut testen.']
                end.append('INFO Kein neuer Patch installiert.')
            report('INFO ─── Ergebnis ───')
            report('INFO '+summary)
            report(f'INFO Erfolgreich: {stats[0]}   |   Dateifehler: {stats[1]}   |   Ungeprüft: {len(chosen)-sum(stats)}')
            for s in end: report(s)
            if not install:
                report('INFO Originaldateien unverändert.')
            elif end[0].startswith('OK '):
                report('INFO Bitte Originalmod und Patch im X4-Erweiterungsmenü aktivieren.')
            self.q.put(('done',status))
        threading.Thread(target=worker).start()

    def poll(self):
        lines=[]
        for _ in range(500):
            try: kind,data=self.q.get_nowait()
            except queue.Empty: break
            if kind=='line': lines.append(data)
            elif kind=='bar': self.bar['value']=data
            elif kind=='installed':
                self.scan_badges()
            elif kind=='old_weapons':
                if data[0]==self.scan_id and data[1]:
                    warning=tr('Waffenänderungen gefunden. Normale Patches neu erstellen und überschreiben.')
                    lines.append('WARN '+warning+' '+', '.join(data[1]))
            elif kind=='badges':
                if data[0]==self.scan_id: self.mods.set_badges(data[1])
            elif kind=='preview':
                if data[0]==self.preview_id:
                    lines.extend(data[1])
                    self.preview_data=data[2:]
                    self.draw_preview()
            elif kind=='index':
                self.groups,self.names,warnings,notes=data
                self.empty=notes[0] if len(self.mods.checked)==1 else 'Keine eigenen JCS-Dateien. Details stehen im Protokoll.'
                lines.extend('INFO '+n for n in notes)
                rows=catalog_rows(self.groups,self.names)
                self.preview_rows=[]
                self.parts.set(rows,set(self.groups)-self.off)
                self.ready=True
                self.unlock()
                self.select(from_index=True)
                self.draw_preview()
                lines.extend('WARN '+x for x in warnings)
            else:
                self.unlock()
                if kind=='fail': lines.append('ERROR '+data)
                self.set_status(data)
        if lines: self.show(lines)
        self.w.after(60,self.poll)

if __name__=='__main__':
    root=tk.Tk()
    Window(root)
    root.mainloop()
