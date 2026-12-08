"""Explicit, small Agent Plan acceptance request; durable caches/pending, no automatic retry."""
from pathlib import Path
import json,hashlib,hmac,secrets
from pipeline import config,read,write,sha,audio,assemble,asr

def validate_video_result(text):
    value=json.loads(text)
    direction=value.get('direction')
    if direction not in ('right','向右'):
        raise ValueError('Synthetic video acceptance did not identify rightward motion')
    start=float(value['start_seconds']);end=float(value['end_seconds'])
    if not (0<=start<end<=3.1):
        raise ValueError('Synthetic video acceptance returned an invalid motion interval')
    return {'direction':direction,'start_seconds':start,'end_seconds':end}

def run(out,video_only=False):
    out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    receipt=out/'cloud-smoke.json'
    result=read(receipt) if receipt.exists() else {'checks':{},'desktop_actions':0}
    cfg=config()
    # Keep an acceptance run bound to its own account/configuration. This is
    # private local evidence, never a credential or a public configuration file.
    binding_path=out/'account-binding.json'
    credential=(cfg.get('VOLC_AGENT_API_KEY')or'').strip()
    if not credential:raise RuntimeError('Configure this runtime Agent Plan account before cloud acceptance')
    binding=read(binding_path)if binding_path.exists()else{'salt':secrets.token_hex(32)}
    identity=hmac.new(bytes.fromhex(binding['salt']),json.dumps(cfg,sort_keys=True).encode('utf-8'),hashlib.sha256).hexdigest()
    if binding.get('identity')and binding['identity']!=identity:raise RuntimeError('Cloud account or configuration changed; use a new acceptance directory')
    if receipt.exists()and not binding_path.exists():raise RuntimeError('Legacy cloud acceptance is unbound; use a new directory to verify the current account')
    write(binding_path,{**binding,'identity':identity})
    from runtime_env import doctor
    health=doctor(task='offline',required=['core','media','cloud_config'],require_smoke=False)
    if not health['local_ready']:raise RuntimeError('Repair local dependencies before cloud acceptance')
    text='环境检查，配音与字幕正常。'
    manifest=out/'manifest.json'
    if not manifest.exists():write(manifest,{'segments':[{'id':'C01','text':text,'lead_ms':200,'tail_ms':200}]})
    stages=('video',) if video_only else ('tts','asr','vision','video')
    for stage in stages:
        if result['checks'].get(stage,{}).get('status')=='passed':
            result['checks'][stage]['reused_completed_acceptance']=True
            continue
        result['active_stage']=stage;write(receipt,result)
        try:
            if stage=='tts':
                from volc_audio import tts
                path=out/'voice/acceptance.wav'
                # Production shared-cache reuse is useful; an explicit account
                # check instead uses a fresh, run-local TTS request/cache.
                tts(text,path,cfg,cache_root=out/'acceptance-tts-cache')
                info=read(path.with_suffix('.tts.json'));rate,pcm=audio(path)
                from volc_audio import validate_words
                validate_words(info['words'],text,len(pcm)/2/rate*1000)
                detail={'model':cfg['TTS_MODEL'],'sample_rate':rate,'words':len(info['words']),
                        'log_id':info.get('log_id'),'audio':str(path),'timestamp_source':info['timestamp_source'],
                        'evidence':'current-account acceptance request','reused_completed_acceptance':False}
            elif stage=='asr':
                import shutil
                source=Path(result['checks']['tts']['audio'])
                external=out/'external.wav'
                if not external.exists():shutil.copy2(source,external)
                placement=out/'external-placement.json'
                if not placement.exists():write(placement,{'segments':[{'id':'E01','text':text,'audio':str(external),'audio_sha256':sha(external)}]})
                asr(placement,cfg)
                info=read(external.with_suffix('.asr.json'))['response']
                from volc_audio import validate_words
                rate,pcm=audio(external)
                validate_words(info['words'],text,len(pcm)/2/rate*1000)
                detail={'model':cfg['ASR_MODEL'],'input_sample_rate':16000,'words':len(info['words']),
                        'log_id':info.get('log_id'),'timestamp_source':info['timestamp_source']}
            elif stage=='vision':
                from PIL import Image,ImageDraw
                image=out/'vision-fixture.png'
                if not image.exists():
                    im=Image.new('RGB',(320,180),'white');draw=ImageDraw.Draw(im)
                    draw.rectangle((90,40,230,140),fill='blue');im.save(image)
                from vision import analyze
                value=analyze([image],'环境连通测试：请用一句话说明图片主体的颜色和形状。',out/'vision')
                texts=[c.get('text','') for o in value.get('output',[]) for c in o.get('content',[]) if c.get('type')=='output_text']
                if not texts:raise ValueError('No vision output text')
                detail={'model':cfg['VISION_MODEL'],'response_id':value.get('id'),'text':' '.join(texts),'image_sha256':sha(image)}
            else:
                from runtime_env import command,configuration,configured_path
                from vision import UnsupportedVideoInput,analyze_video,output_text
                media=configuration().get('media',{})
                ffmpeg=configured_path(media.get('ffmpeg'),'tools/ffmpeg/bin/ffmpeg.exe')
                video=out/'video-fixture.mp4'
                from PIL import Image
                import numpy as np
                def moving_subject_centers():
                    centers=[]
                    for index,second in enumerate((0.4,2.4)):
                        frame=out/f'video-fixture-check-{index}.png'
                        command([ffmpeg,'-v','error','-y','-ss',str(second),'-i',video,
                                 '-frames:v','1','-threads','1',frame])
                        pixels=np.asarray(Image.open(frame).convert('RGB'))
                        y,x=np.where((pixels[:,:,2]>180)&(pixels[:,:,0]<80)&(pixels[:,:,1]<100))
                        if not len(x):return None
                        centers.append(float(x.mean()))
                    return centers
                centers=moving_subject_centers() if video.exists() else None
                if not centers or centers[1]-centers[0]<100:
                    from PIL import ImageDraw
                    frames_dir=out/'video-fixture-frames';frames_dir.mkdir(exist_ok=True)
                    for index in range(36):
                        image=Image.new('RGB',(320,180),'white')
                        x=30+round(index*210/35)
                        ImageDraw.Draw(image).rectangle((x,60,x+47,107),fill='blue')
                        image.save(frames_dir/f'frame-{index:03d}.png')
                    command([ffmpeg,'-v','error','-y','-framerate','12','-i',
                             frames_dir/'frame-%03d.png','-t','3','-an','-c:v','libx264',
                             '-pix_fmt','yuv420p','-movflags','+faststart','-map_metadata','-1',video])
                    centers=moving_subject_centers()
                if not centers or centers[1]-centers[0]<100:
                    raise ValueError('Synthetic video fixture does not show the expected rightward movement')
                prompt=('只输出 JSON，格式为 {"direction":"right或其他方向",'
                        '"start_seconds":0.0,"end_seconds":3.0}。描述蓝色方块运动方向和大致起止秒数。')
                try:
                    response=analyze_video(video,prompt,out/'video-analysis')
                    input_mode='agent_plan_video'
                except UnsupportedVideoInput:
                    from PIL import Image
                    import subprocess
                    frames=[]
                    for index,second in enumerate((0.4,2.4)):
                        frame=out/f'video-frame-{index}.png'
                        command([ffmpeg,'-v','error','-y','-ss',str(second),'-i',video,
                                 '-frames:v','1','-threads','1',frame])
                        frames.append(frame)
                    from vision import analyze
                    response=analyze(frames,prompt+' 帧按时间先后排列。',out/'video-frame-analysis')
                    input_mode='agent_plan_timed_frames'
                text=output_text(response)
                if not text:raise ValueError('No readable Agent Plan video analysis')
                motion=validate_video_result(text)
                detail={'model':cfg.get('VIDEO_MODEL') or cfg['VISION_MODEL'],
                        'response_id':response.get('id'),'text':text,'motion':motion,'input_mode':input_mode,
                        'video_sha256':sha(video)}
            result['checks'][stage]={'status':'passed',**detail}
        except Exception as e:
            result['checks'][stage]={'status':'failed','error_type':type(e).__name__,
                                     'error':str(e)[:500],
                                     'pending_policy':'preserve; no automatic resubmission'}
            write(receipt,result)
            return result
        write(receipt,result)
    result.update(active_stage=None,status='passed');write(receipt,result);return result

if __name__=='__main__':
    import argparse,sys
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--video-only',action='store_true');a=p.parse_args()
    result=run(a.output,video_only=a.video_only);print(json.dumps(result,ensure_ascii=False))
    if result.get('status')!='passed':sys.exit(1)
