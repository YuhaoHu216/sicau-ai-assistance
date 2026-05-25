import hashlib
import random
import string

class MD5Util:
    @staticmethod
    def md5Password(password, salt, times):
        result = password + salt
        for _ in range(times):
            result = hashlib.md5(result.encode('utf-8')).hexdigest()
        return result
    
    @staticmethod
    def generateSalt(length=20):
        chars = string.ascii_letters + string.digits
        return ''.join(random.choice(chars) for _ in range(length))
    
    @staticmethod
    def generateToken():
        return hashlib.md5(str(random.random()).encode('utf-8')).hexdigest() + hashlib.md5(str(random.random()).encode('utf-8')).hexdigest()