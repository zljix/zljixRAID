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

def frame_ready(page):
    page.wait_for_function('document.getElementById("backupFrame").getAttribute("srcdoc")?.length > 1000')
    frame = page.frame_locator('#backupFrame')
    frame.locator('main').wait_for()
    return frame

def frame_obj(page):
    return page.locator('#backupFrame').element_handle().content_frame()

def switch(page, area):
    page.locator('#areaSwitch [data-area="' + area + '"]').click()
    page.wait_for_function('(a) => document.body.dataset.area === a', arg=area)

def check_frame_height(page, label):
    frame = frame_obj(page)
    # ResizeObserver and postMessage must both run after DOM replacement.
    page.wait_for_timeout(120)
    content = frame.evaluate('Math.ceil(document.body.getBoundingClientRect().height)')
    box = page.locator('#backupFrame').bounding_box()
    check('iframe contains full content: ' + label, box is not None and box['height'] >= content,
          {'frame': None if box is None else box['height'], 'content': content})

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
        check('version 2.2.0', page.locator('meta[name=app-version]').get_attribute('content') == "2.2.0")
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
        inner = frame_ready(page)
        frame = frame_obj(page)
        check('backup uses embedded srcdoc', page.locator('#backupFrame').get_attribute('srcdoc') is not None)
        check('backup has no external src', page.locator('#backupFrame').get_attribute('src') in [None, ''])
        check('backup has separate storage key', frame.evaluate('STORE') == 'backup-laboratorij-2026-v1')
        check('RAID main hidden for backup', page.locator('#main').is_hidden())
        check('RAID nav hidden for backup', page.locator('#raidNav').is_hidden())
        learner = 'QA-INTEGRATION-LEARNER-LOCAL-ONLY-4938'
        inner.locator('#studentStart').fill(learner)
        inner.locator('#startStudent').click()
        inner.locator('[data-mission=m1]').first.click()
        m = frame.evaluate('LESSONS[0]')
        base_selector = '[data-answer="m1:base"][value="' + str(m['base']['answer']) + '"]'
        inner.locator(base_selector).check()
        frame.evaluate('window.__integrationMountSentinel = 4938')
        switch(page, 'raid')
        check('RAID failed disk survives area switch', page.evaluate('failed.has(0)'))
        page.locator('#raidNav [data-nav=report]').click()
        page.locator('#raidNav [data-nav=lab]').click()
        switch(page, 'kopije')
        frame = frame_obj(page)
        check('same iframe window remains mounted', frame.evaluate('window.__integrationMountSentinel') == 4938)
        check('backup selected draft survives switches and RAID rerender', inner.locator(base_selector).is_checked())
        check('backup draft remains unsubmitted', frame.evaluate('xp()') == 0)
        inner.locator('[data-check=base]').click()
        inner.locator('[data-stage="1"]').first.click()
        for _ in range(len(m['example']) - 1):
            inner.locator('#nextEx').click()
        for i in range(len(m['order'])):
            inner.locator('[data-seq="' + str(i) + '"]').click()
        inner.locator('#checkSeq').click()
        inner.locator('[data-stage="2"]').first.click()
        for i in range(frame.evaluate('conditions("m1").length')):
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
        check('backup mission completed through embedded UI', frame.evaluate('missionScore("m1")') == 100)
        check_frame_height(page, 'completed mission')
        inner.locator('nav [data-nav=lab]').click()
        inner.locator('[data-strategy=inc]').click()
        inner.locator('#targetDay').select_option('5')
        required = frame.evaluate('B.neededIds(B.buildSets("inc"),5)')
        for sid in required:
            inner.locator('[data-select-set=' + sid + ']').check()
        inner.locator('#restore').click()
        inner.locator('#verifyRestore').click()
        check('embedded inc restore verified', frame.evaluate('lab.result.ok && lab.verified'))
        switch(page, 'raid'); switch(page, 'kopije')
        check('backup working restore survives area switch', frame.evaluate('lab.result.ok && lab.verified && lab.target===5'))
        check_frame_height(page, 'restored data')
        inner.locator('[data-lost=I2]').click()
        inner.locator('#restore').click()
        check('missing copy correctly rejects embedded restore', frame.evaluate('!lab.result.ok && lab.result.state===null'))
        check('backup did not overwrite old RAID storage', page.evaluate('localStorage.getItem("raid-laboratorij-2026-v1")') == legacy_raw)
        inner.locator('nav [data-nav=report]').click()
        with page.expect_download() as job:
            inner.locator('#exportReport').click()
        report_path = artifacts / 'backup-report.json'
        job.value.save_as(report_path); downloads.append(str(report_path))
        report = json.loads(report_path.read_text())
        check('embedded backup JSON export', report['summary']['xp'] == 100 and report['progress']['name'] == learner)
        # Print is invoked inside the correct document, never a hidden sibling app.
        page.evaluate('window.__printCount=0; window.print=()=>window.__printCount++; void 0')
        frame.evaluate('window.__printCount=0; window.print=()=>window.__printCount++; void 0')
        inner.locator('#printReport').click()
        check('backup print invoked in iframe only', frame.evaluate('window.__printCount') == 1 and page.evaluate('window.__printCount') == 0)
        switch(page, 'raid')
        page.locator('#raidNav [data-nav=report]').click()
        page.locator('#printReport').click()
        check('RAID print invoked in parent only', page.evaluate('window.__printCount') == 1 and frame.evaluate('window.__printCount') == 1)
        page.emulate_media(media='print')
        check('printing RAID hides backup host', page.locator('#backupHost').is_hidden())
        page.emulate_media(media='screen')
        switch(page, 'kopije')
        # Third area: same mounted frame, current disk evidence, and separate local state.
        switch(page, 'diskovi')
        page.wait_for_function('document.getElementById("diskFrame").getAttribute("srcdoc")?.length > 1000')
        disk_ui = page.frame_locator('#diskFrame')
        disk_frame = page.locator('#diskFrame').element_handle().content_frame()
        disk_ui.locator('main').wait_for()
        check('disk area has separate storage key', disk_frame.evaluate('KEY') == 'zljix-diskovi-2026-v1')
        check('backup hidden when disk area is active', page.locator('#backupHost').is_hidden())
        disk_ui.locator('nav [data-nav=practice]').click()
        disk_ui.locator('#name').fill('QA-DISKS-LOCAL-ONLY-4938')
        disk_ui.locator('[data-action=setname]').click()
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
        check('disk practical task 30 from real model state', disk_frame.evaluate('pracScore()') == 30)
        disk_ui.locator('[data-action=submitpractice]').click()
        check('disk submission preserved', disk_frame.evaluate('state.practiceChecks.best') == 30)
        switch(page, 'kopije'); switch(page, 'diskovi')
        check('disk practical work survives switches', disk_frame.evaluate('pracScore()') == 30)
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
        for case, expected in [('sizeA', 16384), ('sizeB', 12288)]:
            disk_ui.locator('#preset').select_option(case)
            disk_action('loadpreset')
            disk_ui.locator('#amount').fill('4096')
            disk_action('extend')
            check('NTFS '+case, disk_frame.evaluate('current(lab).p.len') == expected)
            check('NTFS file intact '+case, disk_frame.evaluate('used(current(lab).p)===5368709120n'))
        disk_ui.locator('#preset').select_option('video')
        disk_action('loadpreset')
        disk_action('move')
        check('failed move intact', disk_frame.evaluate('current(lab).p.files.length===1 && !lab.message.ok'))
        disk_ui.locator('nav [data-nav=recovery]').click()
        for step in ['copy1','edit','copy2','unplug','incident','E','verify','connect','F2','verify','next','incident','open','replace','rebuild','verify']:
            if step == 'incident':
                disk_ui.locator('#recPredict').select_option('yes')
            disk_action('rec-'+step)
        check('verified both recovery paths', disk_frame.evaluate('recoveryReport().completed') == 2)
        disk_ui.locator('nav [data-nav=report]').click()
        with page.expect_download() as job:
            disk_action('export')
        merged = artifacts / 'disk-recovery.json'
        job.value.save_as(merged)
        disk_action('newstudent')
        disk_ui.locator('#diskImport').set_input_files(str(merged))
        disk_ui.get_by_text('Rad je uvezen.', exact=False).wait_for()
        check('imported work', disk_frame.evaluate('recoveryReport().completed===2 && pracScore()===30 && state.practiceChecks.best===30'))
        switch(page, 'kopije')
        # Export must contain authored resources only, not current DOM or pupil data.
        marker = 'QA-RUNTIME-DOM-INJECTION-4938'
        page.evaluate('(marker)=>{const a=document.createElement("aside");a.textContent=marker;a.style.display="none";document.body.appendChild(a);const s=document.createElement("style");s.textContent="/* "+marker+" */";document.head.appendChild(s)}', marker)
        frame.evaluate('(marker)=>{const a=document.createElement("aside");a.textContent=marker;a.style.display="none";document.body.appendChild(a)}', marker)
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
        fresh_inner = frame_ready(offline)
        check('direct hash opens backup', offline.evaluate('activeArea') == 'kopije' and offline.locator('#backupHost').is_visible())
        check('download opens clean backup onboarding', fresh_inner.locator('#studentStart').is_visible())
        fresh_inner.locator('nav [data-nav=lab]').click()
        check('download backup simulator operational', fresh_inner.locator('#restore').is_visible())
        check_frame_height(offline, 'downloaded simulator')
        offline.screenshot(path=str(artifacts / 'integration-desktop.png'), full_page=True)
        offline.set_viewport_size({'width': 390, 'height': 844})
        for area in ['raid', 'kopije', 'diskovi']:
            switch(offline, area)
            if area == 'raid':
                offline.locator('#raidNav [data-nav=lab]').click()
            elif area == 'kopije':
                fresh_inner.locator('nav [data-nav=lab]').click()
                check_frame_height(offline, 'mobile simulator')
                check('mobile iframe no document horizontal overflow', frame_obj(offline).evaluate('document.documentElement.scrollWidth <= innerWidth'))
            else:
                mobile_disk = offline.frame_locator('#diskFrame')
                mobile_disk.locator('main').wait_for()
                mobile_disk_frame = offline.locator('#diskFrame').element_handle().content_frame()
                check('mobile disk iframe no document horizontal overflow', mobile_disk_frame.evaluate('document.documentElement.scrollWidth <= innerWidth'))
                offline.wait_for_timeout(120)
                height = mobile_disk_frame.evaluate('Math.ceil(document.body.getBoundingClientRect().height)')
                check('mobile disk iframe height fits content', offline.locator('#diskFrame').bounding_box()['height'] >= height)
            check('mobile outer document no horizontal overflow ' + area, offline.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        offline.screenshot(path=str(artifacts / 'integration-mobile.png'), full_page=True)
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
