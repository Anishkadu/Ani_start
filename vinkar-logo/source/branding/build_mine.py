"""The branding with your own phone number and email in it:  python3 build_mine.py contact.json <folder>
contact.json: {"phone": "+91 ...", "mail": "...", "wa": "https://wa.me/91..."}
This project is public on GitHub, so both the file and the folder must be outside it. Run build_branding.py and build_film.py first: the rest is copied."""
import os, shutil, subprocess, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); who,out=map(os.path.abspath,sys.argv[1:3])
assert not any((p+os.sep).startswith(os.path.dirname(ROOT)+os.sep) for p in(who,out)),'choose a folder outside this project'
shutil.rmtree(out,ignore_errors=True); shutil.copytree(os.path.join(ROOT,'branding'),out)
subprocess.run([sys.executable,os.path.join(HERE,'build_branding.py'),'print/business-card','print/pictures/business-card','print-at-home/2-','print-at-home/pictures/2-','viinkar-brand-guide','viinkar-texts'],check=True,env=dict(os.environ,CONTACT=who,OUT=out))
