"""Agent Plan Responses adapter for video and image based footage review."""
import base64,json
from pathlib import Path
import requests
from pipeline import read,write,sha,fingerprint,config

ENDPOINT='https://ark.cn-beijing.volces.com/api/plan/v3/responses'


class UnsupportedVideoInput(ValueError):
    """The configured Agent Plan model rejected the video input content type."""


def output_text(response):
    return '\n'.join(content['text'] for item in response.get('output', [])
                     for content in item.get('content', [])
                     if item.get('type') == 'message' and content.get('type') == 'output_text').strip()


def _request(content, prompt, out, cfg, model, identity_inputs, media_kind):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    url=cfg.get('VISION_ENDPOINT',ENDPOINT)
    if url!='https://ark.cn-beijing.volces.com/api/plan/v3/responses':raise ValueError('Unverified Agent Plan endpoint')
    identity=fingerprint({'model':model,'protocol':2,'prompt':prompt,media_kind:identity_inputs})
    done=out/(identity+'.json');pending=out/(identity+'.pending.json')
    if done.exists():return read(done)
    if pending.exists():raise ValueError('Uncertain request preserved; reconcile before resubmitting')
    key=cfg.get('VOLC_AGENT_API_KEY');assert key,'Missing dedicated Agent Plan key'
    try:
        with pending.open('x',encoding='utf-8') as stream:
            json.dump({'identity':identity,'model':model,'media_kind':media_kind,'status':'submitted'},stream)
    except FileExistsError as error:
        raise ValueError('Another request owns this media analysis; reconcile its pending receipt first') from error
    if done.exists():
        pending.unlink(missing_ok=True)
        return read(done)
    with requests.post(url,headers={'Authorization':'Bearer '+key},json={'model':model,'input':[{'role':'user','content':content}],'store':False,'stream':True,'max_output_tokens':5000,'reasoning':{'effort':'low'}},stream=True,timeout=(30,120),allow_redirects=False) as r:
        if r.status_code!=200:
            detail=getattr(r,'text','')
            if media_kind=='videos' and r.status_code in (400,404,415,422) and any(
                    marker in detail.lower() for marker in ('unsupported video','input_video','video_url','video input')):
                write(out/(identity+'.unsupported.json'),{'identity':identity,'model':model,'status':'unsupported'})
                pending.unlink(missing_ok=True)
                raise UnsupportedVideoInput('Configured Agent Plan model does not accept video input')
            raise RuntimeError('Agent Plan HTTP '+str(r.status_code))
        result=None
        for line in r.iter_lines():
            if not line.startswith(b'data:'):continue
            raw=line[5:].strip()
            if raw==b'[DONE]':break
            event=json.loads(raw)
            if event.get('type')=='response.completed':result=event['response'];break
        if not result:raise RuntimeError('Incomplete response; pending retained')
    write(done,result);pending.unlink();return result


def analyze(images,prompt,out):
    from PIL import Image
    cfg=config();model=cfg.get('VISION_MODEL','doubao-seed-2.1-pro')
    content=[{'type':'input_text','text':prompt}]
    for frame in images:
        with Image.open(frame) as im:
            kind=im.format.lower();assert kind in ('png','jpeg');im.verify()
        content.append({'type':'input_image','image_url':'data:image/'+kind+';base64,'+base64.b64encode(Path(frame).read_bytes()).decode()})
    return _request(content,prompt,out,cfg,model,[sha(frame) for frame in images],'images')


def analyze_video(video,prompt,out):
    cfg=config();model=cfg.get('VIDEO_MODEL') or cfg.get('VISION_MODEL','doubao-seed-2.1-pro')
    identity=sha(video)
    unsupported=Path(out)/(fingerprint({'model':model,'protocol':2,'prompt':prompt,'videos':[identity]})+'.unsupported.json')
    if unsupported.is_file():raise UnsupportedVideoInput('Configured Agent Plan model does not accept video input')
    payload=base64.b64encode(Path(video).read_bytes()).decode('ascii')
    content=[{'type':'input_text','text':prompt},
             {'type':'input_video','video_url':'data:video/mp4;base64,'+payload}]
    return _request(content,prompt,out,cfg,model,[identity],'videos')
