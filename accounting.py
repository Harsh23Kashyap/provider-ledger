"""Accounting policies for one country's complete known-provider origins."""
from collections import Counter,defaultdict
from math import fsum

def summarize(origins):
    if not origins:return None
    records=Counter();incidence=Counter();fractional=defaultdict(list)
    for providers in origins.values():
        if not providers or any(not k or n<=0 for k,n in providers.items()):raise ValueError('Expected complete positive provider observations')
        for provider,n in providers.items():
            records[provider]+=n;incidence[provider]+=1;fractional[provider].append(1/len(providers))
    masses={'record':records,'incidence':incidence,'fractional':{p:fsum(v) for p,v in fractional.items()}}
    result={}
    for arm,values in masses.items():
        total=fsum(values.values());hhi=fsum((v/total)**2 for v in values.values())
        result[arm]={'mass':total,'hhi':hhi,'finite_count_score':None if arm=='fractional' else hhi-1/total,'providers':dict(sorted(values.items()))}
    return result

def primary(country_rows,target_countries):
    missing=[c for c in target_countries if not country_rows.get(c)]
    if missing:return {'state':'incomplete','missing_countries':missing,'mean_absolute_hhi_difference':None}
    differences=[country_rows[c]['fractional']['hhi']-country_rows[c]['record']['hhi'] for c in target_countries]
    return {'state':'complete','countries':len(target_countries),'mean_absolute_hhi_difference':fsum(abs(v) for v in differences)/len(differences),'mean_signed_hhi_difference':fsum(differences)/len(differences)}
