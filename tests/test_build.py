import importlib.util,pathlib,unittest
p=pathlib.Path(__file__).resolve().parents[1]/'scripts'/'build.py'
s=importlib.util.spec_from_file_location('build',p); b=importlib.util.module_from_spec(s); s.loader.exec_module(b)
class ParserTests(unittest.TestCase):
 def test_normalize(self): self.assertEqual(b.parse('# c\n+.Example.COM\nexample.com # c\nchrome\n'),{'example.com','chrome'})
 def test_reject_syntax(self):
  for v in ['DOMAIN-SUFFIX,example.com','regexp:.*','*.example.com','<html>','-bad.example','a..com','a_b.com','']:
   with self.subTest(v=v),self.assertRaises(ValueError): b.parse(v)
 def test_suffix_boundary(self):
  self.assertFalse(b.covered('a.google.com',{'google.com'}))
  self.assertTrue(b.covered('google.com',{'google.com'}))
  self.assertFalse(b.covered('notgoogle.com',{'google.com'}))
 def test_preserve_explicit_child(self):
  owners={'github.com'}
  other={'github.com','api.github.com','assets.api.github.com'}
  self.assertEqual({d for d in other if not b.covered(d,owners)},{'api.github.com','assets.api.github.com'})
 def test_empty_override(self):
  self.assertEqual(b.parse('# empty',allow_empty=True),set())
 def test_direct_exact(self):
  proxy={'example.com','api.example.com'}; direct={'api.example.com'}
  self.assertEqual(proxy-direct,{'example.com'})
  with self.assertRaises(ValueError): b.parse('https://tracker.example/announce?passkey=secret')
class TrackerTests(unittest.TestCase):
 def test_extract(self):
  domains,ips=b.parse_trackers('udp://tracker.example.com:6969/announce\nhttps://tracker.example.com/announce\nudp://[2001:db8::1]:80/announce\nhttp://1.2.3.4:80/announce')
  self.assertEqual(domains,{'tracker.example.com'})
  self.assertEqual(ips,{'1.2.3.4','2001:db8::1'})
 def test_reject_credentials(self):
  with self.assertRaises(ValueError): b.parse_trackers('http://user:password@tracker.example/announce')
class IPTests(unittest.TestCase):
 def test_split_and_collapse(self):
  d=b.parse_ips('1.2.0.0/25\n1.2.0.128/25\n2001:db8::/32\n')
  self.assertEqual([str(x) for x in d[4]],['1.2.0.0/24'])
  self.assertEqual(len(d[6]),1)
 def test_bad_network(self):
  for value in ['','1.2.3.4/24','not-a-network']:
   with self.subTest(value=value),self.assertRaises(ValueError): b.parse_ips(value)
if __name__=='__main__': unittest.main()
