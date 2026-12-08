import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import vision

class VisionTests(unittest.TestCase):
    def test_completed_cache_and_pending_guard(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);f=p/'frame.png';Image.new('RGB',(8,8)).save(f)
            class Response:
                status_code=200
                def __enter__(self):return self
                def __exit__(self,*a):pass
                def iter_lines(self):yield b'data: '+json.dumps({'type':'response.completed','response':{'status':'completed','id':'test'}}).encode()
            with patch('vision.config',return_value={'VOLC_AGENT_API_KEY':'fixture'}),patch('vision.requests.post',return_value=Response()) as post:
                self.assertEqual(vision.analyze([f],'task',p/'cache')['id'],'test')
                vision.analyze([f],'task',p/'cache');self.assertEqual(post.call_count,1)
                post.side_effect=RuntimeError('interrupted')
                with self.assertRaises(RuntimeError):vision.analyze([f],'other',p/'cache')
                with self.assertRaises(ValueError):vision.analyze([f],'other',p/'cache')
                self.assertEqual(post.call_count,2)

    def test_video_payload_uses_configured_model_and_returns_readable_content(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);video=root/'clip.mp4';video.write_bytes(b'video-fixture')
            class Response:
                status_code=200
                text=''
                def __enter__(self):return self
                def __exit__(self,*a):pass
                def iter_lines(self):
                    body={'type':'response.completed','response':{'status':'completed','id':'video-result',
                        'output':[{'type':'message','content':[{'type':'output_text','text':'主体向右移动。'}]}]}}
                    yield b'data: '+json.dumps(body).encode()
            cfg={'VOLC_AGENT_API_KEY':'fixture','VIDEO_MODEL':'video-model'}
            with patch('vision.config',return_value=cfg),patch('vision.requests.post',return_value=Response()) as post:
                response=vision.analyze_video(video,'Describe the motion.',root/'cache')
            request=post.call_args.kwargs['json']
            self.assertEqual(request['model'],'video-model')
            self.assertEqual(request['input'][0]['content'][1]['type'],'input_video')
            self.assertTrue(request['input'][0]['content'][1]['video_url'].startswith('data:video/mp4;base64,'))
            self.assertEqual(vision.output_text(response),'主体向右移动。')

    def test_video_input_rejection_is_cached_as_unsupported(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);video=root/'clip.mp4';video.write_bytes(b'video-fixture')
            class Response:
                status_code=415
                text='Unsupported input_video content type'
                def __enter__(self):return self
                def __exit__(self,*a):pass
                def iter_lines(self):return iter(())
            with patch('vision.config',return_value={'VOLC_AGENT_API_KEY':'fixture'}),patch('vision.requests.post',return_value=Response()) as post:
                for _ in range(2):
                    with self.assertRaises(vision.UnsupportedVideoInput):
                        vision.analyze_video(video,'Describe the motion.',root/'cache')
                self.assertEqual(post.call_count,1)
                self.assertTrue(list((root/'cache').glob('*.unsupported.json')))
                self.assertFalse(list((root/'cache').glob('*.pending.json')))
if __name__=='__main__':unittest.main()
