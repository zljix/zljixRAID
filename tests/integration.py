#!/usr/bin/env python3
"""Exercise the complete offline application in Chromium.

Requires Python Playwright and a local Chromium executable. Run:
BROWSER_EXECUTABLE=/path/to/chromium python tests/integration.py
Optional: --source /path/to/index.html --artifacts /tmp/pohrana-qa
No web server or network is used. Screenshots/reports go to a temporary directory
unless --artifacts is supplied; learner state is isolated in a fresh browser context.
"""
import argparse
import json
import os
import shutil
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source', type=Path, default=Path(__file__).resolve().parents[1] / 'index.html')
parser.add_argument('--artifacts', type=Path)
args = parser.parse_args()
source = args.source.resolve()
artifacts = args.artifacts or Path(tempfile.mkdtemp(prefix='pohrana-integration-'))
artifacts.mkdir(parents=True, exist_ok=True)
executable = os.environ.get('BROWSER_EXECUTABLE') or shutil.which('chromium') or shutil.which('google-chrome')
if not executable:
    raise SystemExit('Set BROWSER_EXECUTABLE to a local Chromium executable.')
checks, errors, requests, downloads = [], [], [], []

def check(label, condition, evidence=None):
    row = {'label': label, 'ok': bool(condition)}
    if evidence is not None:
        row['evidence'] = evidence
    checks.append(row)
    if not condition:
        raise AssertionError(label + (': ' + str(evidence) if evidence is not None else ''))

def area_ready(page, selector):
    host = page.locator(selector)
    host.locator("main").wait_for(state="visible")
    check(selector + " uses an open root in the main page",
          host.evaluate("el => Boolean(el.shadowRoot) && el.ownerDocument === document"))
    return host


def switch(page, area):
    page.locator('#areaSwitch [data-area="' + area + '"]').click()
    page.wait_for_function('(a) => document.body.dataset.area === a', arg=area)


def check_layout(host, label):
    metrics = host.evaluate("""el => {
        const rect = el.getBoundingClientRect();
        const content = el.shadowRoot.querySelector('main').getBoundingClientRect();
        const page = document.scrollingElement;
        return {height: rect.height, overflow: getComputedStyle(el).overflowY,
                contained: rect.bottom + 2 >= content.bottom,
                reachable: page.scrollHeight + 2 >= content.bottom + scrollY};
    }""")
    check("normal page flow: " + label, metrics["height"] > 0 and metrics["contained"]
          and metrics["reachable"] and metrics["overflow"] == "visible", metrics)


def swipe_up(page, session, host_selector, label):
    # This is real touch input to the compositor, not a synthetic scroll event or scrollTo().
    start = page.evaluate("""selector => {
        const host = document.querySelector(selector);
        for (const fraction of [0.83, 0.76, 0.7]) {
            const y = Math.round(innerHeight * fraction);
            for (const x of [Math.round(innerWidth / 2), 60, innerWidth - 60]) {
                if (document.elementFromPoint(x, y) !== host) continue;
                const hit = host.shadowRoot.elementFromPoint(x, y);
                if (hit && !hit.closest("textarea, select, input, .log"))
                    return {x, y, scroll: scrollY, hit: hit.tagName};
            }
        }
        return null;
    }""", host_selector)
    check("gesture begins on simulator content: " + label, start is not None, start)
    def dispatch(kind, y):
        points = [] if y is None else [{"x": start["x"], "y": y, "id": 1}]
        session.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})
    dispatch("touchStart", start["y"])
    for step in range(1, 13):
        dispatch("touchMove", round(start["y"] * (1 - 0.7 * step / 12)))
    # Let the drag stop before lifting the finger, avoiding an unbounded fling.
    page.wait_for_timeout(140)
    dispatch("touchEnd", None)
    page.wait_for_function("before => scrollY > before + 100", arg=start["scroll"], timeout=3500)
    end = page.evaluate("window.scrollY")
    check("touch moves the top-level page: " + label, end > start["scroll"] + 100,
          {"before": start["scroll"], "after": end})


def check_mobile_touch(browser, url, width, height):
    context = browser.new_context(viewport={"width": width, "height": height},
                                  is_mobile=True, has_touch=True, offline=True)
    mobile = context.new_page()
    mobile.on("pageerror", lambda e: errors.append(str(e)))
    mobile.on("request", lambda r: requests.append(r.url))
    session = context.new_cdp_session(mobile)
    try:
        mobile.goto(url + "#diskovi")
        disks = area_ready(mobile, "#diskHost")
        check("direct disks hash on mobile", mobile.evaluate("document.body.dataset.area") == "diskovi")
        check_layout(disks, f"{width}px disks")
        check("mobile viewport width", mobile.evaluate("window.innerWidth") == width)
        swipe_up(mobile, session, "#diskHost", f"{width}px disks")
        swipe_up(mobile, session, "#diskHost", f"{width}px disks second drag")
        mobile.screenshot(path=str(artifacts / f"touch-disks-{width}.png"))
        switch(mobile, "kopije")
        copies = area_ready(mobile, "#backupHost")
        copies.locator("nav [data-nav=lab]").tap()
        copies.locator("#restore").wait_for()
        check_layout(copies, f"{width}px copies")
        swipe_up(mobile, session, "#backupHost", f"{width}px copies")
        check("mobile simulator has a single document", len(mobile.frames) == 1)
    finally:
        context.close()


def saved(page, key):
    return page.evaluate("key => JSON.parse(localStorage.getItem(key))", key)


# Read only the published lesson data in this test, without opening up production closures.
standalone = Path(__file__).resolve().parents[1] / "downloads" / "Sigurnosne_kopije_simulator.html"
lesson_source = standalone.read_text(encoding="utf-8").split("const LESSONS =", 1)[1].lstrip()
first_lesson = json.JSONDecoder().raw_decode(lesson_source)[0][0]
backup_key = "backup-laboratorij-2026-v1"
disk_key = "zljix-diskovi-2026-v1"


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=executable, headless=True, args=['--no-sandbox'])
    context = browser.new_context(viewport={'width': 1365, 'height': 1000}, offline=True, accept_downloads=True)
    page = context.new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: requests.append(r.url))
    page.on('dialog', lambda d: d.accept())
    try:
        page.goto(source.as_uri())
        page.wait_for_selector('#areaSwitch')
        check('new application title', page.title() == 'Laboratorij pohrane i oporavka')
        check('version 2.2.2', page.locator('meta[name=app-version]').get_attribute('content') == "2.2.2")
        math_result = page.evaluate('testResult')
        check('existing RAID mathematics', not math_result['failures'], math_result)
        check('legacy RAID storage key', page.evaluate('STORE') == 'raid-laboratorij-2026-v1')
        old = {'name': 'QA-OLD-RAID-STATE-4938', 'done': {'r0:base': 10},
               'first': {'r0:base': {'correct': True, 'help': False, 'level': 'standard'}},
               'tries': {'r0:base': 1}, 'hints': {}, 'experiments': {}, 'level': 'standard'}
        page.evaluate('(v) => localStorage.setItem("raid-laboratorij-2026-v1", JSON.stringify(v))', old)
        legacy_raw = page.evaluate('localStorage.getItem("raid-laboratorij-2026-v1")')
        page.reload()
        check('legacy pupil loaded', page.evaluate('progress.name') == old['name'])
        check('legacy score loaded', page.evaluate('score()') == 10)
        check('legacy bytes preserved on load', page.evaluate('localStorage.getItem(STORE)') == legacy_raw)
        page.locator('[data-fail="0"]').click()
        check('RAID work state prepared', page.evaluate('failed.has(0)'))
        switch(page, 'kopije')
        inner = area_ready(page, '#backupHost')
        check('single document with no external frame', len(page.frames) == 1 and page.locator('iframe').count() == 0)
        check('RAID main hidden for backup', page.evaluate('document.getElementById("main").hidden'))
        check('RAID nav hidden for backup', page.locator('#raidNav').is_hidden())
        learner = 'QA-INTEGRATION-LEARNER-LOCAL-ONLY-4938'
        inner.locator('#studentStart').fill(learner)
        inner.locator('#startStudent').click()
        inner.locator('[data-mission=m1]').first.click()
        check('separate backup storage', saved(page, backup_key)['name'] == learner)
        m = first_lesson
        base_selector = '[data-answer="m1:base"][value="' + str(m['base']['answer']) + '"]'
        inner.locator(base_selector).check()
        original_root = inner.evaluate_handle('el => el.shadowRoot')
        switch(page, 'raid')
        check('RAID failed disk survives area switch', page.evaluate('failed.has(0)'))
        page.locator('#raidNav [data-nav=report]').click()
        page.locator('#raidNav [data-nav=lab]').click()
        switch(page, 'kopije')
        check('original backup root remains mounted',
              inner.evaluate('(el, original) => el.shadowRoot === original', original_root))
        original_root.dispose()
        check('backup selected draft survives switches and RAID rerender', inner.locator(base_selector).is_checked())
        check('backup draft remains unsubmitted', not saved(page, backup_key)['records'])
        inner.locator('[data-check=base]').click()
        inner.locator('[data-stage="1"]').first.click()
        for _ in range(len(m['example']) - 1):
            inner.locator('#nextEx').click()
        for i in range(len(m['order'])):
            inner.locator('[data-seq="' + str(i) + '"]').click()
        inner.locator('#checkSeq').click()
        inner.locator('[data-stage="2"]').first.click()
        experiments = inner.locator('[data-run-exp]').count()
        check('the first backup lesson has two conditions', experiments == 2)
        for i in range(experiments):
            inner.locator('[data-predict="' + str(i) + ':yes"]').click()
            inner.locator('[data-run-exp="' + str(i) + '"]').click()
        inner.locator('[data-answer="m1:compare"][value="' + str(m['compare']['answer']) + '"]').check()
        inner.locator('[data-check=compare]').click()
        inner.locator('[data-stage="3"]').first.click()
        for key in ['q1', 'q2']:
            inner.locator('[data-answer="m1:' + key + '"][value="' + str(m[key]['answer']) + '"]').check()
            inner.locator('[data-check=' + key + ']').click()
        for i, question in enumerate(m['transfer']):
            inner.locator('[data-answer="m1:transfer-' + str(i) + '"][value="' + str(question['answer']) + '"]').check()
        inner.locator('[data-check=transfer]').click()
        check('backup mission completed through embedded UI', '100 / 100 XP' in inner.locator('.stagehead .pill').inner_text())
        check_layout(inner, 'completed mission')
        inner.locator('nav [data-nav=lab]').click()
        inner.locator('[data-strategy=inc]').click()
        inner.locator('#targetDay').select_option('5')
        required = ['F0', 'I1', 'I2', 'I3', 'I4', 'I5']
        for sid in required:
            inner.locator('[data-select-set=' + sid + ']').check()
        inner.locator('#restore').click()
        inner.locator('#verifyRestore').click()
        check('embedded inc restore verified', inner.get_by_text('Provjera uspješna.', exact=True).is_visible())
        switch(page, 'raid'); switch(page, 'kopije')
        check('backup working restore survives area switch', inner.get_by_text('Provjera uspješna.', exact=True).is_visible()
              and inner.locator('#targetDay').input_value() == '5')
        check_layout(inner, 'restored data')
        inner.locator('[data-lost=I2]').click()
        inner.locator('#restore').click()
        check('missing copy correctly rejects embedded restore', inner.get_by_text('Povrat nije potvrđen.', exact=True).is_visible()
              and inner.locator('#verifyRestore').count() == 0)
        check('backup did not overwrite old RAID storage', page.evaluate('localStorage.getItem("raid-laboratorij-2026-v1")') == legacy_raw)
        inner.locator('nav [data-nav=report]').click()
        with page.expect_download() as job:
            inner.locator('#exportReport').click()
        report_path = artifacts / 'backup-report.json'
        job.value.save_as(report_path); downloads.append(str(report_path))
        report = json.loads(report_path.read_text())
        check('embedded backup JSON export', report['summary']['xp'] == 100 and report['progress']['name'] == learner)
        # Printing uses the same window and only the active view is visible.
        page.evaluate("window.__printedAreas=[]; window.print=()=>window.__printedAreas.push(document.body.dataset.area); void 0")
        inner.locator('#printReport').click()
        check('backup print invoked', page.evaluate('window.__printedAreas') == ['kopije'])
        page.emulate_media(media='print')
        check('printing backup hides RAID', inner.is_visible() and page.evaluate('document.getElementById("main").hidden'))
        page.emulate_media(media='screen')
        switch(page, 'raid')
        page.locator('#raidNav [data-nav=report]').click()
        page.locator('body > main').locator('#printReport').click()
        check('RAID print invoked', page.evaluate('window.__printedAreas') == ['kopije', 'raid'])
        page.emulate_media(media='print')
        check('printing RAID hides backup host', page.locator('#backupHost').is_hidden())
        page.emulate_media(media='screen')
        switch(page, 'diskovi')
        disk_ui = area_ready(page, '#diskHost')
        check('backup hidden when disk area is active', page.locator('#backupHost').is_hidden())
        disk_ui.locator('nav [data-nav=practice]').click()
        disk_ui.locator('#name').fill('QA-DISKS-LOCAL-ONLY-4938')
        disk_ui.locator('[data-action=setname]').click()
        check('separate disk storage', saved(page, disk_key)['name'] == 'QA-DISKS-LOCAL-ONLY-4938')
        for number, fsname, drive in [(1, 'exFAT', 'D'), (2, 'NTFS', 'E')]:
            disk_ui.locator('[data-action=pickdisk][data-disk="' + str(number) + '"]').click()
            disk_ui.locator('#style').select_option('GPT')
            disk_ui.locator('[data-action=init]').click()
            disk_ui.locator('[data-action=create]').click()
            disk_ui.locator('#fs').select_option(fsname)
            disk_ui.locator('[data-action=format]').click()
            disk_ui.locator('#letter').select_option(drive)
            disk_ui.locator('[data-action=letter]').click()
            disk_ui.locator('#fsize').select_option('5368709120')
            disk_ui.locator('[data-action=write]').click()
        check('disk practical task 30 from real model state', disk_ui.locator('.metric b').first.inner_text() == '30 / 30')
        disk_ui.locator('[data-action=submitpractice]').click()
        check('disk submission preserved', saved(page, disk_key)['practiceChecks']['best'] == 30)
        switch(page, 'kopije'); switch(page, 'diskovi')
        check('disk practical work survives switches', disk_ui.locator('.metric b').first.inner_text() == '30 / 30')
        disk_ui.locator('nav [data-nav=report]').click()
        with page.expect_download() as job:
            disk_ui.locator('[data-action=export]').click()
        disk_report_path = artifacts / 'disk-report.json'
        job.value.save_as(disk_report_path); downloads.append(str(disk_report_path))
        disk_report = json.loads(disk_report_path.read_text())
        check('disk JSON export contains submission evidence', disk_report['practical']['submissions']['best'] == 30)
        switch(page, 'kopije')
        # Same free capacity, different physical adjacency.
        switch(page, 'diskovi')
        disk_ui.locator('nav [data-nav=lab]').click()
        def disk_action(action):
            disk_ui.locator('[data-action="'+action+'"]').click()
        for case, expected in [('sizeA', '16 GiB'), ('sizeB', '12 GiB')]:
            disk_ui.locator('#preset').select_option(case)
            disk_action('loadpreset')
            disk_ui.locator('#amount').fill('4096')
            disk_action('extend')
            selected = disk_ui.locator('[data-action=pick][data-disk="1"][data-part="1"]')
            check('NTFS ' + case, selected.get_by_text(expected, exact=True).is_visible())
            check('NTFS file intact ' + case, selected.get_by_text('5 GiB zauzeto', exact=True).is_visible())
        disk_ui.locator('#preset').select_option('video')
        disk_action('loadpreset')
        disk_action('move')
        check('failed move intact', disk_ui.locator('#files tbody tr').count() == 1
              and 'Izvor je ostao netaknut.' in disk_ui.locator('#files').inner_text())
        disk_ui.locator('nav [data-nav=recovery]').click()
        for step in ['copy1','edit','copy2','unplug','incident','E','verify','connect','F2','verify','next','incident','open','replace','rebuild','verify']:
            if step == 'incident':
                disk_ui.locator('#recPredict').select_option('yes')
            disk_action('rec-'+step)
        check('verified both recovery paths', disk_ui.get_by_text('2 / 2 pokusa', exact=True).is_visible())
        disk_ui.locator('nav [data-nav=report]').click()
        with page.expect_download() as job:
            disk_action('export')
        merged = artifacts / 'disk-recovery.json'
        job.value.save_as(merged)
        evidence = json.loads(merged.read_text())
        check('recovery export contains both verified experiments',
              evidence['recovery']['completed'] == 2 and all(r['verified'] for r in evidence['recovery']['experiments']))
        disk_action('newstudent')
        disk_ui.locator('#diskImport').set_input_files(str(merged))
        disk_ui.get_by_text('Rad je uvezen.', exact=False).wait_for()
        check('imported work', saved(page, disk_key)['practiceChecks']['best'] == 30
              and saved(page, disk_key)['practice']['disks'] == evidence['practical']['disks']
              and disk_ui.locator('.metric').filter(has_text='Od diska do povrata').locator('b').inner_text() == '2 / 2')
        switch(page, 'kopije')
        # Export must contain authored resources only, not current DOM or pupil data.
        marker = 'QA-RUNTIME-DOM-INJECTION-4938'
        page.evaluate('(marker)=>{const a=document.createElement("aside");a.textContent=marker;a.style.display="none";document.body.appendChild(a);const s=document.createElement("style");s.textContent="/* "+marker+" */";document.head.appendChild(s)}', marker)
        inner.evaluate('(el, text) => {const a=document.createElement("aside"); a.textContent=text; a.hidden=true; el.shadowRoot.append(a)}', marker)
        with page.expect_download() as job:
            page.locator('#downloadApp').click()
        export_path = artifacts / job.value.suggested_filename
        job.value.save_as(export_path); downloads.append(str(export_path))
        raw = export_path.read_bytes()
        check('canonical combined download filename', export_path.name == 'Laboratorij_pohrane_i_oporavka.html')
        check('download byte-for-byte equals clean authored index', raw == source.read_bytes(), {'download': len(raw), 'source': source.stat().st_size})
        check('download excludes current learner names', learner.encode() not in raw and old['name'].encode() not in raw and b'QA-DISKS-LOCAL-ONLY-4938' not in raw)
        check('download excludes injected runtime DOM', marker.encode() not in raw)
        check('download includes backup code and storage key', b'backup-laboratorij-2026-v1' in raw)
        check('no source loading requests for embedded document', not any(url.startswith(('https:', 'http:')) for url in requests))
        # A fresh context proves that the downloaded file has all three apps offline and no embedded work.
        clean = browser.new_context(viewport={'width': 1365, 'height': 1000}, offline=True)
        offline = clean.new_page(); offline.on('pageerror', lambda e: errors.append(str(e)))
        offline.on('request', lambda r: requests.append(r.url))
        offline.goto(export_path.as_uri())
        check('download opens with clean RAID state', offline.evaluate('score()===0 && progress.name===""'))
        check('download retains RAID mathematics', not offline.evaluate('testResult.failures.length'))
        offline.goto(export_path.as_uri() + '#kopije')
        fresh_inner = area_ready(offline, '#backupHost')
        check('direct hash opens backup', offline.evaluate('activeArea') == 'kopije' and offline.locator('#backupHost').is_visible())
        check('download opens clean backup onboarding', fresh_inner.locator('#studentStart').is_visible())
        fresh_inner.locator('nav [data-nav=lab]').click()
        check('download backup simulator operational', fresh_inner.locator('#restore').is_visible())
        check_layout(fresh_inner, 'downloaded simulator')
        offline.screenshot(path=str(artifacts / 'integration-desktop.png'), full_page=True)
        offline.set_viewport_size({'width': 390, 'height': 844})
        for area in ['raid', 'kopije', 'diskovi']:
            switch(offline, area)
            if area == 'raid':
                offline.locator('#raidNav [data-nav=lab]').click()
            elif area == 'kopije':
                fresh_inner.locator('nav [data-nav=lab]').click()
                check_layout(fresh_inner, 'mobile simulator')
            else:
                mobile_disk = area_ready(offline, '#diskHost')
                check_layout(mobile_disk, 'mobile disks')
            check('mobile outer document no horizontal overflow ' + area, offline.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        offline.screenshot(path=str(artifacts / 'integration-mobile.png'), full_page=True)
        for width, height in [(440, 956), (390, 844)]:
            check_mobile_touch(browser, export_path.as_uri(), width, height)
        check('no browser JavaScript errors', not errors, errors)
        check('offline test made no network requests', not any(url.startswith(('https:', 'http:')) for url in requests), requests)
        clean.close()
    except Exception as exc:
        errors.append(str(exc))
        try:
            page.screenshot(path=str(artifacts / 'failure.png'), full_page=True)
        except Exception:
            pass
        raise
    finally:
        report = {'checks': checks, 'passed': sum(c['ok'] for c in checks), 'total': len(checks),
                  'errors': errors, 'requests': requests, 'downloads': downloads, 'artifacts': str(artifacts)}
        (artifacts / 'integration-results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
        print(json.dumps(report, ensure_ascii=False, indent=2))
        browser.close()
