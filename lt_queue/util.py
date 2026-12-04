import hashlib


def make_hashkey(seed):
    '''
    Generate a hashkey (string)

    hashlib requires bytes on Python 3. The seed is always a submission identifier or a
    request payload fragment, so it is normalised to text first and encoded explicitly:
    relying on the default encoding would make the digest depend on the interpreter's
    locale.
    '''
    h = hashlib.md5()
    h.update(str(seed).encode('utf-8'))
    return h.hexdigest()

def get_request_ip(request):
    '''
    Retrieve the IP origin of a Django request
    '''
    ip = request.META.get('HTTP_X_REAL_IP','') # nginx reverse proxy
    if not ip:
        ip = request.META.get('REMOTE_ADDR','None')
    return ip
