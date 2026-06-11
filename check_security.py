import json
import sys
import urllib.request
from cvss import CVSS3, CVSS2

def get_vuln_severity(vuln_id):
    url = f"https://api.osv.dev/v1/vulns/{vuln_id}"
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            
            severities = data.get('severity', [])
            max_score = 0.0
            for sev in severities:
                sev_type = sev.get('type')
                score_str = sev.get('score')
                if not score_str:
                    continue
                try:
                    if sev_type == 'CVSS_V3' or score_str.startswith('CVSS:3'):
                        c = CVSS3(score_str)
                        max_score = max(max_score, c.scores()[0])
                    elif sev_type == 'CVSS_V2' or score_str.startswith('AV:'):
                        c = CVSS2(score_str)
                        max_score = max(max_score, c.scores()[0])
                except Exception as e:
                    print(f"Error parsing vector {score_str}: {e}")
            
            if not severities:
                db_spec = data.get('database_specific', {})
                if isinstance(db_spec, dict):
                    cvss = db_spec.get('cvss', {})
                    if isinstance(cvss, dict):
                        score = cvss.get('score') or cvss.get('baseScore')
                        if score:
                            return float(score)
            return max_score
    except Exception as e:
        print(f"Failed to fetch vulnerability details for {vuln_id}: {e}")
        return 10.0  # Fallback to high severity to be safe in case of API issues

def main():
    try:
        with open('audit.json') as f:
            audit_data = json.load(f)
    except FileNotFoundError:
        print("No audit.json found.")
        sys.exit(0)
    except json.JSONDecodeError:
        print("Invalid audit.json content.")
        sys.exit(1)

    dependencies = audit_data.get('dependencies', [])
    high_vulnerabilities = []

    for dep in dependencies:
        name = dep.get('name')
        version = dep.get('version')
        vulns = dep.get('vulns', [])
        for vuln in vulns:
            vuln_id = vuln.get('id')
            print(f"Checking severity of vulnerability {vuln_id} in {name}@{version}...")
            score = get_vuln_severity(vuln_id)
            print(f"Vulnerability {vuln_id} has CVSS base score: {score}")
            if score >= 7.0:
                high_vulnerabilities.append({
                    'package': name,
                    'version': version,
                    'id': vuln_id,
                    'score': score,
                    'description': vuln.get('description', '')
                })

    if high_vulnerabilities:
        print("\n[SECURITY FAIL] High or Critical vulnerabilities found:")
        for v in high_vulnerabilities:
            print(f"- {v['package']}@{v['version']} - {v['id']} (Score: {v['score']})")
        sys.exit(1)
    else:
        print("\n[SECURITY PASS] No High or Critical vulnerabilities found.")
        sys.exit(0)

if __name__ == '__main__':
    main()
