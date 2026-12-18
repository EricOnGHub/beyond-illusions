"""Editorial series metadata and ordering shared by publication and validation."""
import re
from email.utils import parsedate_to_datetime

def series_path(name):
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    if not slug:
        raise ValueError('Series title must have a valid URL slug')
    return 'series/' + slug + '/'

def series_catalog(posts):
    groups = {}
    paths = {}
    for article in posts:
        name = article.get('series')
        number = article.get('seriesPart')
        if not name and number is None:
            continue
        if not isinstance(name,str) or not name.strip() or name != name.strip():
            raise ValueError('Series title is required for a series part')
        if type(number) is not int or number < 1:
            raise ValueError('Series part must be a positive integer')
        path = series_path(name)
        if path in paths and paths[path] != name:
            raise ValueError('Conflicting series URL: '+path)
        paths[path] = name
        group = groups.setdefault(name, {'name':name,'path':path,'parts':[],'total':None,'description':None})
        if any(p['seriesPart']==number for p in group['parts']):
            raise ValueError(f'Duplicate series part: {name} {number}')
        declared = article.get('seriesTotal')
        if declared is not None:
            if type(declared) is not int or declared < number:
                raise ValueError('Series total must be at least its part number')
            if group['total'] is not None and group['total']!=declared:
                raise ValueError('Conflicting series totals: '+name)
            group['total']=declared
        desc = article.get('seriesDescription')
        if desc:
            if not isinstance(desc,str):
                raise ValueError('Series description must be text')
            if group['description'] and group['description']!=desc:
                raise ValueError('Conflicting series descriptions: '+name)
            group['description']=desc
        group['parts'].append(article)
    for group in groups.values():
        group['parts'].sort(key=lambda a:a['seriesPart'])
        highest=group['parts'][-1]['seriesPart']
        if group['total'] is not None and group['total']<highest:
            raise ValueError('Series part exceeds declared total')
        group['total']=group['total'] or highest
        group['description']=group['description'] or ('Read the installments of '+group['name']+' in order.')
    return sorted(groups.values(),key=lambda g:max(parsedate_to_datetime(p['date']) for p in g['parts']),reverse=True)
