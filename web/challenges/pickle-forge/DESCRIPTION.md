# Pickle Forge

**Category:** Web  
**Points:** 500  
**Author:** H4ds

> A quiet museum. A missing flag. Go find it.  
>  
> A little bit guessy.  
>  
> https://misc-pickleforge.challenges.bsides.shellmates.club

## Provided files

No local files were supplied — this is a live website only. The recovered
server source (read through the exploit itself) is described in the writeup.

## Solution

Solved — see [WRITEUP.md](WRITEUP.md) and [`solution/`](solution/). The chain is:
decode the Flask session cookie → find the SSO client secret reused as the
session key → forge a cookie → exploit pickle deserialization at
`/login/callback` → read `/flag.txt`.
