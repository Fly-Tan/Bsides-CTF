const token = await (await fetch(
  'http://169.254.169.254/latest/api/token',
  { method: 'PUT', headers: { 'X-aws-ec2-metadata-token-ttl-seconds': '21600' } }
)).text();

const headers = { 'X-aws-ec2-metadata-token': token };

const roles = await (await fetch(
  'http://169.254.169.254/latest/meta-data/iam/security-credentials/',
  { headers }
)).text();

const creds = await (await fetch(
  'http://169.254.169.254/latest/meta-data/iam/security-credentials/web-role',
  { headers }
)).text();
