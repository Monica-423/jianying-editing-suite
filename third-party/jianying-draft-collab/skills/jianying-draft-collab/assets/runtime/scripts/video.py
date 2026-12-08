"""Deterministic real-footage production. Host Agent supplies evidence-based plan/images."""
import argparse,json,subprocess,shutil,math,wave,hashlib,os
from pathlib import Path
import re
import tempfile
from pipeline import read,write,sha,fingerprint,config,assemble,align,asr
from visual_assets import audit_images

IMPORT_FOLDERS = {'video': '002-视频', 'audio': '001-音频', 'images': '003-图像', 'subtitles': '004-字幕'}
AUDIO_FILES = ('旁白.wav', '音乐.wav', '混音.wav')

def ff(args):subprocess.run(['ffmpeg','-v','error','-nostdin','-y',*map(str,args)],check=True)
def probe(path):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
def subtitle_ffmpeg():
    candidates=[Path(__file__).resolve().parents[1]/'tools/ffmpeg/bin/ffmpeg.exe']
    for f in candidates:
        if not f or not Path(f).is_file():continue
        r=subprocess.run([str(f),'-hide_banner','-h','filter=subtitles'],capture_output=True)
        if b'force_style' in r.stdout+r.stderr:return str(f)
    raise RuntimeError('Dedicated full FFmpeg with libass is missing; run skill bootstrap.ps1 -Repair.')
def hlg_to_709_filter(path):
    stream=next(s for s in probe(path)['streams'] if s['codec_type']=='video')
    if stream.get('color_transfer')!='arib-std-b67':return ''
    expected={'color_primaries':'bt2020','color_space':'bt2020nc','color_range':'tv'}
    if any(stream.get(k)!=v for k,v in expected.items()):
        raise ValueError('HLG conversion requires verified BT.2020 non-constant limited-range input tags')
    return 'zscale=primariesin=bt2020:transferin=arib-std-b67:matrixin=bt2020nc:rangein=limited:transfer=linear:npl=100,format=gbrpf32le,tonemap=tonemap=hable:desat=0,zscale=primaries=bt709:transfer=bt709:matrix=bt709:range=limited,format=yuv420p'
def prepare(inputs, project, *, input_directory=None):
    from runtime_env import preflight
    readiness=preflight(task='prepare',music={'mode':'score'})
    if not readiness['ready']:raise RuntimeError('Environment incomplete: '+', '.join(map(str,readiness['failed']))+'; prepare the local capabilities before extracting project media')
    project = Path(project).resolve()
    if project.exists():
        raise ValueError(f'Choose a new project directory: {project}')
    project.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=project.parent, prefix='.jes-prepare-') as staging:
        candidate = Path(staging) / 'project'
        source_root = candidate / 'sources'
        engineering = candidate / 'engineering'
        source_root.mkdir(parents=True)
        engineering.mkdir()
        sources = []
        for i, item in enumerate(inputs, 1):
            original = Path(item).absolute()
            sid = f'S{i:03}'
            digest = sha(original)
            copied = source_root / f'{i:03}-{original.name}'
            shutil.copy2(original, copied)
            if sha(copied) != digest:
                raise ValueError(f'Source copy verification failed: {original.name}')
            info = probe(copied)
            video = next((stream for stream in info['streams'] if stream['codec_type'] == 'video'), None)
            if video is None:
                raise ValueError(f'No video stream: {original.name}')
            duration = round(float(info['format']['duration']) * 1e6)
            subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-threads', '2', '-i', str(copied),
                            '-f', 'null', '-'], check=True, capture_output=True)
            row = {'id': sid, 'path': str(project / 'sources' / copied.name), 'original_path': str(original),
                   'sha256': digest, 'duration_us': duration, 'width': video['width'], 'height': video['height']}
            if input_directory is not None:
                row['input_directory'] = str(input_directory)
            sources.append(row)
            frames = json.loads(subprocess.check_output([
                'ffprobe', '-v', 'error', '-threads', '2', '-select_streams', 'v:0', '-show_frames',
                '-show_entries', 'frame=best_effort_timestamp_time', '-of', 'json', str(copied)]))
            write(engineering / f'{sid}-frame-pts.json', frames)
            frame_options = ['-pix_fmt', 'yuvj420p', '-map_metadata', '-1']
            ff(['-threads', '2', '-i', copied, '-vf', 'fps=1/4,scale=960:-2:out_range=full',
                *frame_options, engineering / f'{sid}-%03d.jpg'])
            for label, timestamp in [('head', 0), ('tail', max(0, duration / 1e6 - .08))]:
                ff(['-threads', '2', '-ss', timestamp, '-i', copied, '-frames:v', '1', '-vf',
                    'scale=960:-2:out_range=full', *frame_options, engineering / f'{sid}-{label}.jpg'])
        write(candidate / 'sources.json', sources)
        write(candidate / 'state.json', {
            'stage': 'prepared',
            'needs': 'Agent: evidence-based duration, observations, production-plan.json, music score and verified image assets',
            'defaults': {'fps': 60, 'music': {'mode': 'score'}, 'image_lane': 'web_chatgpt'},
        })
        candidate.rename(project)
    return status(project)
def status(p):return read(Path(p)/'state.json')
def validate_plan(plan,sources):
    if not isinstance(plan,dict) or plan.get('version')!=1:raise ValueError('production-plan.json must use version 1')
    rows=plan.get('segments')
    if not isinstance(rows,list)or not rows:raise ValueError('Plan preflight failed: segments must be a nonempty array')
    errors=[]
    ids=[row.get('id') for row in rows if isinstance(row,dict)]
    if len(ids)!=len(rows)or any(not isinstance(item,str)or not item for item in ids):errors.append('each segment needs an ID')
    elif len(set(ids))!=len(ids):errors.append('segment IDs must be unique')
    fps=plan.get('fps',60)
    if type(fps)not in(int,float)or not math.isfinite(fps)or fps<=0:errors.append('fps must be a positive finite number')
    project=plan.get('project')or{}
    width=project.get('width',1920);height=project.get('height',1080)
    if type(width)is not int or type(height)is not int or width<=0 or height<=0 or width%2 or height%2:
        errors.append('project width and height must be positive even integers')
    name=plan.get('draft_name')
    if name is not None and (not isinstance(name,str)or not name.strip()or len(name)>80 or re.search(r'[<>:"/\\|?*\x00-\x1f]',name)or name.strip(' .')!=name or name.upper().split('.')[0]in{'CON','PRN','AUX','NUL',*(f'{prefix}{number}'for prefix in('COM','LPT')for number in range(1,10))}):
        errors.append('draft_name must be a short Windows-safe file name without reserved characters or device names')
    if any(not isinstance(row,dict)or type(row.get('frames'))is not int or row.get('frames',0)<=0 for row in rows):errors.append('each segment must have a positive integer frame count')
    if errors:raise ValueError('Plan preflight failed: '+'; '.join(errors))
    limits=plan.get('duration_range_seconds')
    duration=sum(r['frames']for r in rows)/fps
    duration_errors=[]
    if limits is not None:
        if not isinstance(limits,(list,tuple))or len(limits)!=2 or any(type(value)not in(int,float)or not math.isfinite(value)for value in limits)or not 0<limits[0]<=limits[1]:
            duration_errors.append('duration_range_seconds must contain an increasing pair of positive numbers')
        elif not limits[0]<=duration<=limits[1]:
            duration_errors.append(f'timeline is {duration:.3f}s, outside duration_range_seconds {limits[0]:.3f} to {limits[1]:.3f}s')
    if duration_errors:raise ValueError('Plan preflight failed: '+'; '.join(duration_errors))
    for r in rows:
        if bool(r.get('source_id'))==bool(r.get('image_id')):
            errors.append(f'{r["id"]}: choose exactly one source video or image')
        if r.get('source_id'):
            source=sources.get(r['source_id'])
            if source is None:
                errors.append(f'{r["id"]}: unknown source_id {r["source_id"]}')
                continue
            start=r.get('source_start_us',0);end=r.get('source_end_us',source['duration_us']);speed=r.get('speed',1)
            if type(start)is not int or type(end)is not int or not 0<=start<end<=source['duration_us']:
                errors.append(f'{r["id"]}: source interval must stay inside the source duration')
                continue
            if type(speed)not in(int,float)or not math.isfinite(speed)or speed<=0:
                errors.append(f'{r["id"]}: speed must be a positive finite number')
                continue
            required=r['frames']/fps*1e6*speed
            if not r.get('hold_tail') and start+required>end:
                errors.append(f'{r["id"]}: source interval is shorter than the planned segment')
    if errors:raise ValueError('Plan preflight failed: '+'; '.join(errors))
    return rows
def build(project, *, defer_registration=False):
    p=Path(project).resolve();eng=p/'engineering';plan=read(p/'production-plan.json');plan.setdefault('draft_name',p.name);sources={s['id']:s for s in read(p/'sources.json')};rows=validate_plan(plan,sources)
    project_spec=plan.get('project',{})
    output_width=int(project_spec.get('width',1920));output_height=int(project_spec.get('height',1080))
    from music import legacy_cache,request_identity
    from music_adapter import plan_ready,MusicPlanRequired
    # Work out the existing voice-cache identity before any paid request. A legacy
    # music cache is accepted only against that actual, already cached narration.
    fps=plan.get('fps',60)
    manifest={'segments':[{'id':r['id'],'text':r['text'],'slot_ms':r['frames']/fps*1000,'lead_ms':r.get('lead_ms',350),'tail_ms':r.get('tail_ms',250)} for r in rows]}
    cfg=config();cfg['SUBTITLE_MAX_CHARS']='14'
    voice=eng/('voice-'+fingerprint({'manifest':manifest,'config':{k:v for k,v in cfg.items() if 'KEY' not in k and 'SECRET' not in k}})[:12])
    music_options=plan.get('music');legacy=None
    if (voice/'continuous.wav').is_file()and (voice/'caption-report.json').is_file():
        legacy=legacy_cache(voice/'continuous.wav',read(voice/'caption-report.json').get('cues',[]),eng/'music',music_options)
    if legacy:music_spec={'mode':'none'};music_identity='legacy:'+legacy['identity']
    else:
        ready=plan_ready(music_options,p)
        if not ready['ready']:
            write(p/'state.json',{'stage':'needs_music_plan','reason':ready['reason'],'action':'Author a scene-appropriate score or choose file/none, then resume; narration synthesis has not started'})
            return status(p)
        music_spec=ready['spec'];music_identity=request_identity(music_spec,base_dir=p)
    nr=eng/'native.json'
    if (p/'delivery/剪映草稿').exists():
        previous=read(nr)if nr.is_file()else{}
        if previous.get('music_identity')!=music_identity and not legacy:
            raise ValueError('Music source or implementation changed for an existing native draft. Create a new project version; preserve the saved timeline and reuse unchanged voice/video caches.')
    from runtime_env import preflight as task_preflight
    expected_voice_state={'manifest_sha256':hashlib.sha256(json.dumps(manifest,ensure_ascii=False,indent=2).encode('utf-8')).hexdigest(),
        'config':fingerprint({k:v for k,v in cfg.items() if 'KEY' not in k and 'SECRET' not in k})}
    cached_voice=all((voice/name).is_file()for name in ('continuous.wav','caption-report.json','captions.srt','assembly-state.json'))and read(voice/'assembly-state.json')==expected_voice_state
    required=['core','media','font','music','native']if cached_voice else None
    preflight=task_preflight(p,task='video',music=music_spec,required=required)
    if not preflight['ready']:raise RuntimeError('Environment incomplete: '+', '.join(map(str,preflight['failed']))+'; repair the reported capabilities before production')
    if music_spec['mode']=='score':
        from music_adapter import prepare_score
        try:
            prepared_score=prepare_score(music_spec['score'],eng/'music/score')
            if abs(prepared_score['validation']['seconds']-sum(r['frames']for r in rows)/fps)>1/48000:
                raise MusicPlanRequired('Revise the score form and tail to match the planned picture duration before narration synthesis')
        except MusicPlanRequired as error:
            write(p/'state.json',{'stage':'needs_music_plan','reason':str(error),'action':'Resolve the score review before narration synthesis, then resume'})
            return status(p)
    subtitle_ffmpeg()  # Check local capabilities before any paid synthesis.
    for s in sources.values():assert sha(s['path'])==s['sha256'],'Source changed'
    images=plan.get('images',{});missing=[r['image_id'] for r in rows if r.get('image_id') and r['image_id'] not in images]
    if missing:write(p/'state.json',{'stage':'needs_images','image_ids':missing});return status(p)
    for key,img in images.items():
        assert img['qa']=={'facts':'passed','text':'passed','visual':'passed'}
        assert sha(p/img['path'])==img['sha256']
    try:
        image_audit=audit_images(p,plan,sources)
    except ValueError as error:
        write(p/'state.json',{'stage':'needs_image_audit','reason':str(error),'action':'Complete Chrome Create image provenance and static-page usage; run video audit-images'})
        return status(p)
    write(eng/'image-audit.json',image_audit)
    eng.mkdir(exist_ok=True);assert 48000%fps==0
    manifest_path=eng/'narration.json';write(manifest_path,manifest)
    write(p/'state.json',{'stage':'synthesizing','voice':str(voice)})
    placement=assemble(manifest_path,voice,cfg,synthesize=True,resume=voice.exists())
    if not (voice/'captions.srt').exists():
        asr(placement,cfg)  # Reuses validated TTS words; external ASR only when necessary.
        align(placement,cfg)
    report=read(voice/'caption-report.json')
    if plan.get('caption_phrases'):
        from captions import reflow
        from pipeline import stamp
        cues=reflow(read(placement),read(voice/'alignment-audit.json'),plan['caption_phrases'])
        (voice/'captions.srt').write_text('\n\n'.join(f'{i}\n{stamp(c["start_ms"])} --> {stamp(c["end_ms"])}\n{c["text"]}' for i,c in enumerate(cues,1))+'\n',encoding='utf-8-sig')
        write(voice/'caption-report.json',{'cues':cues,'warnings':[],'reviewed_semantic_boundaries':True})
    else:
        cues=report['cues']
        if report.get('warnings') and not plan.get('caption_reviewed'):
            write(p/'state.json',{'stage':'needs_caption_review','report':str(voice/'caption-report.json'),'action':'Agent reviews clauses; set caption_phrases or caption_reviewed, then resume'})
            return status(p)
    assert all(len(c['text'])<=14 for c in cues)
    out=p/'delivery';package=out/'剪映导入包'
    legacy_layout=(out/'剪映草稿').is_dir() and (package/'audio').is_dir() and not (package/IMPORT_FOLDERS['audio']).is_dir()
    folders={name:name for name in IMPORT_FOLDERS} if legacy_layout else IMPORT_FOLDERS
    audio_files=AUDIO_FILES if legacy_layout else tuple(f'{i:03}-{name}' for i,name in enumerate(AUDIO_FILES,1))
    narration_file, music_file, mix_file=audio_files
    for name in folders.values():(package/name).mkdir(parents=True,exist_ok=True)
    from music import create
    try:music=create(voice/'continuous.wav',cues,eng/'music',music_options if legacy else music_spec,base_dir=p)
    except MusicPlanRequired as error:
        write(p/'state.json',{'stage':'needs_music_plan','reason':str(error),'action':'Revise the score/source; completed narration remains cached for resume'})
        return status(p)
    for source,dest in zip(('dialogue.wav','bgm.wav','mix.wav'),audio_files):shutil.copy2(eng/'music'/source,package/folders['audio']/dest)
    caption_file=package/folders['subtitles']/('captions.srt' if legacy_layout else '001-字幕.srt')
    shutil.copy2(voice/'captions.srt',caption_file);write(eng/'cues.json',cues)
    write(p/'state.json',{'stage':'rendering','voice':str(voice)})
    cursor=0;visuals=[];image_ids={}
    for number,r in enumerate(rows,1):
        order=f'{number:02}' if legacy_layout else f'{number:0{max(3,len(str(len(rows))))}}'
        dest=package/folders['video']/f'{order}-{r["id"]}.mp4';signature=fingerprint({'render_profile':'contain-configurable-hlg709-v3','canvas':[output_width,output_height],'row':r,'source':sources.get(r.get('source_id')),'image':images.get(r.get('image_id'))});receipt=eng/(r['id']+'.render.json')
        if r.get('image_id') and r['image_id'] not in image_ids:
            image_id=r['image_id'];image=p/images[image_id]['path']
            image_ids[image_id]=order
            image_name=image_id if legacy_layout else f'{order}-{image_id}'
            shutil.copy2(image,package/folders['images']/(image_name+image.suffix))
        if not (receipt.exists() and dest.exists() and read(receipt).get('signature')==signature and read(receipt).get('sha256')==sha(dest)):
            if r.get('image_id'):
                im=images[r['image_id']];source=p/im['path'];args=['-loop','1','-i',source];vf=f'scale={output_width}:{output_height}:force_original_aspect_ratio=decrease,pad={output_width}:{output_height}:(ow-iw)/2:(oh-ih)/2:white,fps={fps}'
            else:
                source=sources[r['source_id']]['path'];args=['-threads','2','-ss',r.get('source_start_us',0)/1e6,'-i',source];vf=f"trim=duration={(r.get('source_end_us',sources[r['source_id']]['duration_us'])-r.get('source_start_us',0))/1e6},setpts=(PTS-STARTPTS)/{r.get('speed',1)},scale={output_width}:{output_height}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={output_width}:{output_height}:(ow-iw)/2:(oh-ih)/2:white,setsar=1,fps={fps}"
                color_filter=hlg_to_709_filter(source)
                if color_filter:vf=vf.replace(',pad=',','+color_filter+',pad=',1)
                if r.get('hold_tail'):vf+=f',tpad=stop_mode=clone:stop_duration={r["frames"]/fps}'
                if r.get('speed',1)!=1:vf+=",drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='"+str(r['speed'])+"x':x=80:y=80:fontsize=50:fontcolor=white:box=1:boxcolor=black@0.5"
            ff([*args,'-vf',vf,'-frames:v',r['frames'],'-an','-c:v','libx264','-preset','fast','-crf','20','-threads','2','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-map_metadata','-1',dest]);write(receipt,{'signature':signature,'sha256':sha(dest)})
        start=round(cursor/fps*1e6);cursor+=r['frames'];visuals.append({'id':r['id'],'path':str(dest.relative_to(package)).replace('\\','/'),'start_us':start,'duration_us':round(cursor/fps*1e6)-start,'volume':0})
    total=round(cursor/fps*1e6)
    draft={'schema_version':2,'project':{'width':output_width,'height':output_height,'fps':fps},'tracks':[{'id':'picture','type':'video','segments':visuals}]}
    for name,file in [('narration',narration_file),('music',music_file)]:draft['tracks'].append({'id':name,'type':'audio','segments':[{'id':name+'01','path':folders['audio']+'/'+file,'start_us':0,'duration_us':total,'volume':1}]})
    caption_y=-.63 if output_height>output_width else -.85
    draft['tracks'].append({'id':'captions','type':'text','segments':[{'id':f'C{i:03}','text':c['display_text'],'start_us':c['start_ms']*1000,'duration_us':(c['end_ms']-c['start_ms'])*1000,'style':{'size':7,'align':1},'clip_settings':{'transform_y':caption_y},'border':{'color':[0,0,0],'width':20}} for i,c in enumerate(cues)]});write(package/'draft-plan.json',draft)
    timeline={'fps':fps,'total_frames':cursor,'duration_us':total,'sources':list(sources.values()),'segments':rows,'visuals':visuals,'cues':cues};write(package/'timeline.json',timeline)
    mix=package/folders['audio']/mix_file
    preview=out/'完整预览.mp4';signature=fingerprint({'draft':draft,'visuals':[sha(package/v['path']) for v in visuals],'mix':sha(mix)});pr=eng/'preview.json'
    picture_signature=fingerprint({'visuals':[(v,sha(package/v['path'])) for v in visuals],'cues':cues})
    if not (pr.exists() and preview.exists() and read(pr).get('signature')==signature):
        if pr.exists() and preview.exists() and read(pr).get('picture_signature')==picture_signature:
            temp=eng/'remux.mp4'
            ff(['-i',preview,'-i',mix,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-map_metadata','-1',temp])
            temp.replace(preview);write(pr,{'signature':signature,'picture_signature':picture_signature})
        else:
            (eng/'concat.txt').write_text('\n'.join("file '"+(package/v['path']).as_posix()+"'" for v in visuals)+'\n',encoding='utf-8')
            ff(['-f','concat','-safe','0','-i',eng/'concat.txt','-i',mix,'-c:v','copy','-c:a','aac','-map_metadata','-1',eng/'preview-clean.mp4'])
            shutil.copy2(caption_file,eng/'preview.srt')
            margin_v=300 if output_height>output_width else 22
            subtitle_size=14 if output_height>output_width else 20
            subprocess.run([subtitle_ffmpeg(),'-v','error','-nostdin','-y','-i','preview-clean.mp4','-vf',f"subtitles=preview.srt:force_style='FontName=Microsoft YaHei,FontSize={subtitle_size},Outline=1,MarginV={margin_v}'",'-c:v','libx264','-preset','fast','-crf','20','-threads','2','-c:a','copy','-map_metadata','-1',str(preview)],cwd=eng,check=True);write(pr,{'signature':signature,'picture_signature':picture_signature})
    import draft_backend as b
    from native_bridge import normalize_created
    native=out/'剪映草稿';identity=fingerprint(draft);nr=eng/'native.json'
    if not (native.exists() and nr.exists() and read(nr)['identity']==identity):
        if native.exists():raise ValueError('Draft changed: use a new project version; existing draft preserved')
        c=b.build(draft,package);app=b.app_dir();destination=b.DEFAULT_PROJECTS/plan.get('draft_name',p.name)
        b.stage(c,native,destination,None,app);receipt=read(native/'batch-receipt.json');receipt.update(backend='bundled_lyra',state='validated',native_validation=normalize_created(native,app,output_width,output_height));write(native/'batch-receipt.json',receipt);write(nr,{'identity':identity,'music_identity':music_identity})
    deferred = defer_registration or os.environ.get('JY_DEFER_REGISTRATION') == '1'
    registration={'registered':False,'reason':'suite will register the verified draft' if deferred else 'application running'}
    if not deferred and not b.running():
        destination=Path(read(native/'batch-receipt.json')['destination'])
        if destination.exists():
            assert read(destination/'draft_meta_info.json')['draft_id']==read(native/'draft_meta_info.json')['draft_id'],'Registration conflict'
            registration={'registered':True,'destination':str(destination)}
        else:registration=b.install(native,b.DEFAULT_PROJECTS,b.app_dir())
    write(p/'state.json',{'stage':'built','import_package':str(package),'draft':str(native),'preview':str(preview),'duration_us':total,'registration':registration,'in_app_playback':'pending user verification'});return validate(p)
def validate(project):
    p=Path(project);package=p/'delivery/剪映导入包';d=read(package/'draft-plan.json');t=read(package/'timeline.json')
    from draft_backend import validate as check,build as generate,app_dir
    from native_bridge import validate as native_check
    file_result=check(generate(d,package));n=t['total_frames'];fps=t['fps']
    for v in t['visuals']:
        stream=next(s for s in probe(package/v['path'])['streams'] if s['codec_type']=='video');assert int(stream['nb_frames'])==round(v['duration_us']*fps/1e6)
    numbered_audio=package/IMPORT_FOLDERS['audio']
    audio_dir=numbered_audio if numbered_audio.is_dir() else package/'audio'
    audio_files=tuple(f'{i:03}-{name}' for i,name in enumerate(AUDIO_FILES,1)) if audio_dir==numbered_audio else AUDIO_FILES
    for name in audio_files:
        with wave.open(str(audio_dir/name)) as w:assert w.getnframes()==n*48000//fps
    for c in t['cues']:assert c['display_text']==c['text'] and c['text'] and len(c['text'])<=14
    for s in t['sources']:assert sha(s['path'])==s['sha256']
    report={'file_checks':file_result,'native':native_check(p/'delivery/剪映草稿',app_dir()),'source_unchanged':True,'in_app_playback':'pending user','desktop_actions':0};write(p/'engineering/validation.json',report);return report
def main():
    a=argparse.ArgumentParser();a.add_argument('command',choices=['prepare','build','resume','status','validate','audit-images']);a.add_argument('--project',required=True);a.add_argument('--inputs',nargs='+');a.add_argument('--images-only',action='store_true');x=a.parse_args()
    if x.images_only and x.command!='audit-images':a.error('--images-only is only supported by audit-images')
    result=audit_images(x.project,images_only=x.images_only) if x.command=='audit-images' else prepare(x.inputs,x.project) if x.command=='prepare' else status(x.project) if x.command=='status' else validate(x.project) if x.command=='validate' else build(x.project)
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
