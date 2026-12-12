import { StrictMode, useEffect, useState, type FormEvent } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

type Metadata = {width?:number; height?:number; duration?:string; fps?:string; codec?:string; audio?:boolean};
type Project = {id:string; title:string; created:string; metadata:Metadata; video_url:string};
type Page = 'Estúdio'|'Novo projeto'|'Motores de IA'|'Diagnóstico';
const pages: Page[] = ['Estúdio','Novo projeto','Motores de IA','Diagnóstico'];

async function api<T>(path:string, options:RequestInit={}):Promise<T>{
  const headers=new Headers(options.headers);
  if(options.method && options.method!=='GET') headers.set('X-Flora-Request','1');
  const res=await fetch('/api'+path,{...options,headers,credentials:'same-origin',cache:'no-store'});
  if(!res.ok){
    const body=await res.json().catch(()=>({}));
    throw new Error(typeof body.detail==='string'?body.detail:'Falha na requisição ('+res.status+').');
  }
  return res.json() as Promise<T>;
}
function App(){
  const [page,setPage]=useState<Page>('Estúdio');
  const [projects,setProjects]=useState<Project[]>([]);
  const [selected,setSelected]=useState('');
  const [error,setError]=useState('');
  const [notice,setNotice]=useState('');
  const [busy,setBusy]=useState(false);
  const [diag,setDiag]=useState<Record<string,unknown>>({});
  const [file,setFile]=useState<File|null>(null);
  const [title,setTitle]=useState('');
  const [consent,setConsent]=useState(false);
  const [confirm,setConfirm]=useState(false);
  const current=projects.find(p=>p.id===selected);
  async function refresh(preferred?:string){
    const rows=await api<Project[]>('/projects');
    setProjects(rows);
    setSelected(old=>rows.some(p=>p.id===(preferred||old))?(preferred||old):(rows[0]?.id||''));
  }
  useEffect(()=>{refresh().catch(e=>setError(String(e.message||e)));},[]);
  useEffect(()=>{setConfirm(false);},[selected]);
  useEffect(()=>{if(page==='Diagnóstico')api<Record<string,unknown>>('/diagnostics').then(setDiag).catch(e=>setError(String(e.message||e)));},[page]);
  function navigate(p:Page){setPage(p);setError('');setNotice('');}
  async function submit(e:FormEvent<HTMLFormElement>){
    e.preventDefault();
    if(!file||!consent||!title.trim()){setError('Preencha o nome, vídeo e autorização.');return;}
    if(file.size>100*1024*1024){setError('O vídeo excede 100 MiB.');return;}
    setBusy(true);setError('');
    try{
      const body=new FormData();body.append('title',title.trim());body.append('video',file);body.append('consent','true');
      const result=await api<Project>('/projects',{method:'POST',body});
      await refresh(result.id);setTitle('');setFile(null);setConsent(false);setPage('Estúdio');setNotice('Projeto importado.');
    }catch(e){setError(e instanceof Error?e.message:String(e));}finally{setBusy(false);}
  }
  async function remove(){
    if(!current||!confirm)return;
    setBusy(true);setError('');
    try{await api('/projects/'+current.id,{method:'DELETE'});await refresh();setConfirm(false);setNotice('Projeto excluído.');}
    catch(e){setError(e instanceof Error?e.message:String(e));}finally{setBusy(false);}
  }
  return <div className="shell"><aside><div className="brand"><span className="brandicon">FV</span><div>FLORA <strong>VIDEO AI</strong><small>Estúdio inteligente</small></div></div><nav aria-label="Menu">{pages.map(p=><button key={p} className={page===p?'active':''} aria-current={page===p?'page':undefined} onClick={()=>navigate(p)}>{p}</button>)}</nav><footer>v0.2 • Ambiente privado</footer></aside>
  <main><header><div><p className="eyebrow">ESPAÇO DE TRABALHO</p><h1>{page}</h1></div><span className="pill">IA ainda não integrada</span></header>
  {error&&<p role="alert" className="alert">{error}</p>}{notice&&<p role="status" className="notice">{notice}</p>}
  {page==='Estúdio'&&<><div className="toolbar"><label>Projeto <select value={selected} onChange={e=>setSelected(e.target.value)}>{!projects.length&&<option value="">Nenhum projeto</option>}{projects.map(p=><option key={p.id} value={p.id}>{p.title}</option>)}</select></label><button className="primary" onClick={()=>navigate('Novo projeto')}>+ Novo projeto</button></div>
  <div className="monitors"><section className="panel"><h2>Vídeo original</h2>{current?<video key={current.id} src={current.video_url} controls playsInline preload="metadata"/>:<div className="placeholder">Importe um vídeo para começar.</div>}</section><section className="panel"><h2>Resultado</h2><div className="placeholder">Aguardando integração do motor de IA.</div></section></div>
  {current&&<section className="panel details"><h2>Informações do vídeo</h2><div className="metrics">{[['Resolução',current.metadata.width&&current.metadata.height?current.metadata.width+' × '+current.metadata.height:'—'],['FPS',current.metadata.fps??'—'],['Duração (s)',current.metadata.duration??'—'],['Codec',current.metadata.codec??'—'],['Áudio',current.metadata.audio?'Sim':'Não']].map(([k,v])=><div key={k}><small>{k}</small><strong>{v}</strong></div>)}</div><div className="delete"><label><input type="checkbox" checked={confirm} onChange={e=>setConfirm(e.target.checked)}/> Confirmo a exclusão do projeto e do vídeo.</label><button disabled={!confirm||busy} onClick={remove}>Excluir projeto</button></div></section>}</>}
  {page==='Novo projeto'&&<form className="panel form" onSubmit={submit}><h2>Importar vídeo original</h2><label>Nome do projeto<input required maxLength={120} value={title} onChange={e=>setTitle(e.target.value)}/></label><label>Arquivo de vídeo<input required type="file" accept=".mp4,.mov,.avi,.mkv,.webm" onChange={e=>setFile(e.target.files?.[0]??null)}/></label><p className="muted">Até 100 MiB. MP4 com H.264 é recomendado para reprodução no navegador.</p><label className="check"><input type="checkbox" required checked={consent} onChange={e=>setConsent(e.target.checked)}/> Tenho autorização para utilizar o vídeo e as pessoas retratadas.</label><button className="primary" disabled={busy}>{busy?'Validando e salvando…':'Salvar projeto'}</button></form>}
  {page==='Motores de IA'&&<div className="monitors">{[['FaceFusion','Substituição facial'],['Wan Animate / ComfyUI','Substituição corporal e transferência de movimentos']].map(([name,desc])=><section className="panel" key={name}><h2>{name}</h2><p>{desc}</p><p className="muted">Não integrado • sem processamento simulado.</p></section>)}</div>}
  {page==='Diagnóstico'&&<section className="panel"><h2>Servidor de processamento</h2><p className="muted">Dados do servidor, não do celular.</p><dl>{Object.entries(diag).map(([k,v])=><div key={k}><dt>{k}</dt><dd>{typeof v==='boolean'?(v?'Disponível':'Indisponível'):String(v??'—')}</dd></div>)}</dl></section>}
  <p className="muted privacy">Use apenas mídias autorizadas. Mantenha a porta privada e utilize HTTPS.</p></main></div>;
}
createRoot(document.getElementById('root')!).render(<StrictMode><App/></StrictMode>);
