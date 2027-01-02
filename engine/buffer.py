"""Minimal Buffer client (GraphQL + single-request upload). Key: BUFFER_ARROW_API_KEY or BUFFER_API_KEY."""
import base64, json, os, urllib.request
from brand import CONFIG_DIR

CH = json.load(open(os.path.join(CONFIG_DIR, 'channels.json')))


def _key():
    return os.environ.get('BUFFER_ARROW_API_KEY') or os.environ['BUFFER_API_KEY']


def _req(url, data, headers):
    h = {'Authorization': 'Bearer ' + _key(), 'User-Agent': 'brand-engine/1.0', **headers}
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h, method='POST'), timeout=300) as r:
        return r.read(), r.headers


def gql(query, variables=None):
    body, _ = _req('https://api.buffer.com', json.dumps({'query': query, 'variables': variables or {}}).encode(),
                   {'Content-Type': 'application/json'})
    d = json.loads(body)
    if d.get('errors'):
        raise RuntimeError(json.dumps(d['errors'])[:600])
    return d['data']


def upload(path):
    data = open(path, 'rb').read()
    b64 = lambda s: base64.b64encode(s.encode()).decode()
    body, headers = _req('https://uploads.buffer.com/uploads', data, {
        'Tus-Resumable': '1.0.0', 'Content-Type': 'application/offset+octet-stream', 'Upload-Length': str(len(data)),
        'Upload-Metadata': f"filename {b64(os.path.basename(path))},organizationId {b64(CH['organization'])}"})
    try:
        d = json.loads(body)
        return d.get('id') or d.get('assetId') or d['asset']['id']
    except Exception:
        loc = headers.get('Location', '') or headers.get('Asset-Id', '')
        if not loc:
            raise RuntimeError(f'upload gave no asset id: {body[:300]} {dict(headers)}')
        return loc.rstrip('/').split('/')[-1]


def create(post):
    r = gql('mutation($input: CreatePostInput!){createPost(input:$input){__typename ... on PostActionSuccess{post{id status dueAt}} ... on MutationError{message}}}',
            {'input': post})['createPost']
    if 'post' not in r:
        raise RuntimeError(f"{r['__typename']}: {r.get('message')}")
    return r['post']


def posts(statuses=None, after=None, before=None, first=50):
    f = {}
    if statuses:
        f['status'] = statuses
    if after or before:
        f['dueAt'] = {k: v for k, v in (('start', after), ('end', before)) if v}
    d = gql('query($input: PostsInput!, $first: Int){posts(input:$input, first:$first){edges{node{id status dueAt channelId text externalLink error{message} metrics{name value}}}}}',
            {'input': {'organizationId': CH['organization'], 'filter': f}, 'first': first})
    return [e['node'] for e in d['posts']['edges']]


def delete(post_id):
    return gql('mutation($input: DeletePostInput!){deletePost(input:$input){__typename}}', {'input': {'id': post_id}})
