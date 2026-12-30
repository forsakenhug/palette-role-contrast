"""Check solid sRGB palette role pairs against explicit contrast thresholds."""
import argparse
import json
import math
import re
import sys


def luminance(color):
    if not isinstance(color,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',color):
        raise ValueError('require opaque #RRGGBB sRGB colors')
    values=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    linear=[v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4 for v in values]
    return sum(v*w for v,w in zip(linear,(0.2126,0.7152,0.0722)))


def ratio(foreground,background):
    a,b=sorted((luminance(foreground),luminance(background)))
    return (b+0.05)/(a+0.05)


def check(palettes,roles):
    if not isinstance(palettes,dict) or not palettes or not isinstance(roles,list) or not roles:
        raise ValueError('nonempty palettes and roles required')
    report=[]
    names=set()
    for role in roles:
        if not isinstance(role,dict) or not {'name','fg','bg'}<=set(role) or set(role)-{'name','fg','bg','min'}:
            raise ValueError('role requires name, fg, bg and optional min')
        name,fg,bg=role['name'],role['fg'],role['bg']
        if not all(isinstance(s,str) and s for s in (name,fg,bg)) or name in names:
            raise ValueError('unique nonempty role names and token names required')
        names.add(name)
        threshold=role.get('min',4.5)
        if type(threshold) not in (int,float) or not math.isfinite(threshold) or not 1<=threshold<=21:
            raise ValueError('min must be a finite contrast ratio from 1 to 21')
        for palette,tokens in palettes.items():
            if not isinstance(tokens,dict) or not {fg,bg}<=set(tokens):
                raise ValueError(f'missing token for {palette}/{name}')
            contrast=ratio(tokens[fg],tokens[bg])
            report.append({'palette':palette,'role':name,'ratio':contrast,'min':threshold,'pass':contrast>=threshold})
    return report


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__); parser.parse_args(argv)
    try:
        payload=json.load(sys.stdin)
        if not isinstance(payload,dict) or set(payload)!={'palettes','roles'}: raise ValueError('expected palettes and roles')
        report=check(payload['palettes'],payload['roles'])
    except (ValueError,TypeError) as exc:
        print(f'invalid palette fixture: {exc}',file=sys.stderr);return 2
    print(json.dumps(report,indent=2))
    return int(any(not row['pass'] for row in report))


if __name__=='__main__': sys.exit(main())
