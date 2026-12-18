import unittest
from shortsseeker.core import parse_script, build_plan, make_srt, qc_plan, srt_time, ffmpeg_cmd
class T(unittest.TestCase):
    def test_parse(self):
        s=parse_script("Cap one\nVoice one here.\n\nCap two\nVoice two.")
        self.assertEqual(len(s),2); self.assertEqual(s[0]["caption"],"Cap one")
    def test_plan_timing(self):
        p=build_plan(parse_script("A\none two three four five six seven eight nine ten"))
        self.assertEqual(p["width"],1080); self.assertGreaterEqual(p["total_seconds"],2)
    def test_srt(self):
        p=build_plan([{"caption":"Hi","voice":"hello world"}])
        self.assertIn("00:00:00,000 -->",make_srt(p))
    def test_srt_time(self): self.assertEqual(srt_time(65.5),"00:01:05,500")
    def test_qc_long(self):
        p=build_plan([{"caption":"x"*100,"voice":"hi"}])
        self.assertTrue(any("caption" in i for i in qc_plan(p)))
    def test_qc_ok(self):
        p=build_plan([{"caption":"Hi","voice":"hello there friend"}])
        self.assertEqual(qc_plan(p),[])
    def test_ffmpeg_cmd(self):
        p=build_plan([{"caption":"Hi","voice":"hello"}])
        c=ffmpeg_cmd(p,["a.jpg"],None,"c.srt","out.mp4")
        self.assertIn("1080:1920"," ".join(c)); self.assertEqual(c[-1],"out.mp4")
if __name__=="__main__": unittest.main()
