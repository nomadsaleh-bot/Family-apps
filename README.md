# Family apps

Phone apps for Rasheed and Soleiman: homework, school day, teachers' material, football and the school calendar.

- `rasheed/` · Rasheed's Life
- `soleiman/` · Soleiman's Life
- `data/` · snapshot data the pages are built from (no grades or absences)
- `tools/gen_kid.py` · rebuilds both pages from `data/`; `tools/mkicons.py` · starter icons

Hosted with GitHub Pages. Add to the home screen from Safari (Share → Add to Home Screen) or Chrome (⋮ → Add to Home screen).

## Calendar feeds

`rasheed/calendar.ics` and `soleiman/calendar.ics` hold homework due dates, tests, exams, holidays and weekly football (Africa/Cairo time). Subscribe by URL in Google Calendar. Rebuild with `python3 tools/make_ics.py` whenever `data/` changes.
