"""Read an approved GitHub issue snapshot from stdin. Never claim or modify issues."""
import argparse
import json
import re
import sys


def field(body, name):
    values = re.findall(r'^' + name + r':[ \t]*([^\r\n]*)', body, re.M)
    return values[0].strip() if len(values) == 1 else ''


def comment_hold(comments):
    """A possible answer can pause selection. It never authorizes completion."""
    if type(comments) is int and comments == 0:
        return None
    if not isinstance(comments, list):
        return 'check comment history'
    for comment in comments:
        if not isinstance(comment, dict) or not isinstance(comment.get('body'), str):
            return 'check comment history'
        if re.search(r'(?im)^[ \t]*(?:#{1,6}[ \t]+)?(?:\*\*)?answer(?:\*\*)?[ \t]*(?:[:—–-]|$)', comment['body']):
            return 'reconcile possible answer'
    return None


def preview(rows, limit=1):
    issues = {}
    for row in rows:
        number = int(row['number'])
        if number in issues:
            raise ValueError('Duplicate issue number')
        if 'pull_request' not in row and row['title'].startswith('[Investigation] '):
            issues[number] = row
    candidates, held = [], {}
    for number, row in sorted(issues.items()):
        body = row.get('body') or ''
        stage = field(body, 'Stage')
        after = field(body, 'After')
        if row['state'].lower() != 'open':
            continue
        if stage != 'Ready':
            reason = stage if stage in ('Later', 'Active', 'Blocked', 'Answered') else 'check stage'
        elif row.get('assignees') != []:
            reason = 'assigned or ownership unknown'
        elif hold := comment_hold(row.get('comments')):
            reason = hold
        elif after != 'none' and not re.fullmatch(r'#\d+(?:,\s*#\d+)*', after):
            reason = 'check prerequisites'
        else:
            dependencies = [int(n) for n in re.findall(r'#(\d+)', after)]
            waiting = [n for n in dependencies if
                       field(issues.get(n, {}).get('body') or '', 'Stage') != 'Answered']
            if waiting:
                reason = 'needs answer ' + ', '.join(f'#{n}' for n in waiting)
            else:
                candidates.append(number)
                continue
        held[str(number)] = reason
    return {'candidates': candidates[:limit], 'more': len(candidates[limit:]), 'held': held}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, default=1)
    args = parser.parse_args()
    if not 1 <= args.limit <= 50:
        parser.error('Use a limit between 1 and 50')
    try:
        print(json.dumps(preview(json.load(sys.stdin), args.limit)))
    except (KeyError, ValueError, TypeError, AttributeError):
        parser.error('Expected a JSON array of issues from one repository')
