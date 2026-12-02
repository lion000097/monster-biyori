"""Prevent duplicate/held input from skipping a facility reveal card in v1.26.60."""
from pathlib import Path
import sys


def patch_facility_pages(source: str) -> str:
    def change(old: str, new: str) -> None:
        nonlocal source
        if source.count(old) != 1:
            raise ValueError(f'Unexpected facility ceremony layout: {old[:120]}')
        source = source.replace(old, new, 1)

    change('  let index=-1,timers=[],resize=null;',
           '''  let index=-1,timers=[],resize=null,nextCardAt=0;
  const cardHold=matchMedia('(prefers-reduced-motion: reduce)').matches?260:660;''')
    change("  button.onclick=()=>{\n    if(delivery && index<0",
           """  button.addEventListener('keydown',event=>{
    if(event.repeat && ['Enter',' '].includes(event.key))event.preventDefault();
  });
  button.onclick=event=>{
    // Keep each card on screen during its reveal, even when taps are queued.
    if(!dialog.open||performance.now()<nextCardAt||event.timeStamp<nextCardAt)return;
    if(delivery && index<0""")
    change("    stage.classList.remove('reveal91');void stage.offsetWidth;stage.classList.add('reveal91');",
           """    stage.classList.remove('reveal91');void stage.offsetWidth;stage.classList.add('reveal91');
    nextCardAt=performance.now()+cardHold;""")
    return source


if __name__ == '__main__':
    original, output = map(Path, sys.argv[1:])
    output.write_bytes(patch_facility_pages(original.read_bytes().decode()).encode())
