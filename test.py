from sendemails import sendMailLoop
from db import *

createdb()
seeddb()
print(getBloodEmail("B+"))
#sendMailLoop(['aadityaru6407@gmail.com','ghost.forestman@gmail.com'],"Hello from aadi","SUIII")
