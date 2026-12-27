WEB_APP_HTML = r'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#ffffff">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<meta name="description" content="Семейный бюджет: реальные остатки, расходы, обязательные платежи и копилка.">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Семейный бюджет">
<title>Семейный бюджет — панель управления</title>
<style>
:root{--paper:#e4e4e1;--panel:#eaeae7;--ink:#101010;--muted:#666660;--line:rgba(10,10,10,.23);--softline:rgba(10,10,10,.12);--white:#f5f5f2;--accent:#b7c8c1;--radius:0px;--shadow:none}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.45}
button,input,select,textarea{font:inherit;color:inherit}
button{cursor:pointer}
a{color:inherit}
.shell{width:min(1200px,100%);margin:0 auto;padding:0 26px}
body{padding-bottom:calc(96px + env(safe-area-inset-bottom))}
.app-view{display:none;min-height:52vh}
.app-view.active{display:block}
.app-view.active .section-heading:first-child{padding-top:24px}
.home-shortcuts{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:25px 0 14px;border-bottom:1px solid var(--line)}
.home-shortcut-copy{flex:1 1 100%;padding-bottom:8px}
.home-shortcut-copy h2{font-size:clamp(22px,4vw,34px);line-height:1;margin:11px 0 7px;letter-spacing:-.06em;text-transform:uppercase}
.home-shortcut-copy p{margin:0;font-size:11px;color:var(--muted)}
.home-shortcuts .pill{font:inherit;font-size:10px}
.category-only{padding-bottom:10px}
.category-only>.category-list{margin-top:4px}
.savings-layout,.balance-layout{width:min(740px,100%);padding:22px 0}
.savings-layout .line-card,.balance-layout .line-card{width:100%;max-width:620px}
.savings-layout .line-card h3,.balance-layout .line-card h3{font-size:18px}
.operation-forms{grid-template-columns:repeat(2,minmax(0,1fr));gap:26px}
.operation-forms .action-card{padding:22px 20px 24px 0;margin:0}
.operation-forms .action-card:nth-child(2){border-right:0}
.operation-forms .action-number{font-size:42px}
#view-more #history{margin-top:8px}
.bottom-nav{position:fixed;z-index:35;left:50%;transform:translateX(-50%);bottom:0;width:min(720px,100%);display:grid;grid-template-columns:repeat(5,minmax(0,1fr));padding:8px 8px calc(8px + env(safe-area-inset-bottom));background:rgba(228,228,225,.97);border:1px solid var(--line);border-bottom:0;box-shadow:0 -7px 26px rgba(0,0,0,.06);backdrop-filter:blur(12px)}
.bottom-nav button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;min-height:55px;padding:7px 3px 5px;border:0;border-top:2px solid transparent;background:transparent;color:var(--muted);font-size:9px;letter-spacing:.01em}
.bottom-nav button .tab-icon{font-size:17px;line-height:1;color:var(--ink);font-weight:600}
.bottom-nav button .tab-label{white-space:nowrap}
.bottom-nav button.active{border-top-color:var(--ink);background:rgba(255,255,255,.35);color:var(--ink);font-weight:700}
.bottom-nav button:focus-visible{outline:2px solid var(--ink);outline-offset:-2px}
#view-more .table-wrap{margin-bottom:18px}
#view-more .section-heading{scroll-margin-top:15px}

.topbar{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:22px 0;border-bottom:1px solid var(--line)}
.brand{font-size:14px;font-weight:900;letter-spacing:.04em;line-height:1.1}
.brand small{display:block;margin-top:5px;font-size:9px;font-weight:500;letter-spacing:.16em}
.nav{display:flex;align-items:center;gap:22px;flex-wrap:wrap}
.nav a{text-decoration:none;font-size:10px;text-transform:uppercase;letter-spacing:.12em}
.nav a:hover{text-decoration:underline;text-underline-offset:5px}
.nav .logout{border:1px solid var(--ink);background:transparent;padding:8px 12px;font-size:10px}
.hero{position:relative;min-height:350px;padding:46px 0 25px;overflow:hidden;border-bottom:1px solid var(--line)}
.eyebrow{font-size:10px;text-transform:uppercase;letter-spacing:.18em}
.hero h1{position:relative;z-index:1;max-width:650px;margin:26px 0 18px;font-size:clamp(44px,8vw,100px);line-height:.88;letter-spacing:-.085em;font-weight:900;text-transform:uppercase}
.hero h1 span{display:block;font-weight:400;letter-spacing:-.075em}
.hero-bottom{display:flex;justify-content:space-between;align-items:end;gap:24px;position:relative;z-index:1}
.hero-bottom p{max-width:400px;margin:0;color:#454540;font-size:12px}
.wave{position:absolute;right:-3%;top:4px;width:66%;height:300px;opacity:.9;pointer-events:none}
.pill{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--ink);border-radius:30px;padding:10px 16px;background:transparent;font-size:10px;text-transform:uppercase;letter-spacing:.06em;white-space:nowrap}
.pill:hover,.button:hover{background:var(--ink);color:var(--paper)}
.pill.primary,.button.primary{background:var(--ink);color:var(--paper)}
.pill.primary:hover,.button.primary:hover{background:#393936}
.section-heading{display:flex;justify-content:space-between;align-items:end;gap:18px;padding:27px 0 13px;border-bottom:1px solid var(--line)}
.section-heading h2{margin:0;font-size:21px;line-height:1;text-transform:uppercase;letter-spacing:-.05em}
.section-heading p{margin:5px 0 0;color:var(--muted);font-size:11px}
.month-control{display:flex;align-items:center;gap:8px}
.month-control input{width:130px}
input,select,textarea{width:100%;min-width:0;padding:12px 12px;border:1px solid var(--line);background:rgba(255,255,255,.22);border-radius:0;outline:none}
input:focus,select:focus,textarea:focus{border-color:#000;background:rgba(255,255,255,.55)}
label{display:block;margin:0 0 6px;font-size:10px;text-transform:uppercase;letter-spacing:.1em;color:#4a4a46}
.form-field{min-width:0}
.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.form-grid .wide{grid-column:1/-1}
.button{border:1px solid var(--ink);background:transparent;padding:11px 14px;font-size:10px;text-transform:uppercase;letter-spacing:.08em}
.button:disabled{opacity:.4;cursor:not-allowed}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-bottom:1px solid var(--line)}
.stat{padding:22px 20px 23px 0;border-right:1px solid var(--line);margin-right:20px;min-width:0}
.stat:last-child{border-right:0;margin-right:0}
.stat .label{font-size:9px;text-transform:uppercase;letter-spacing:.13em;color:var(--muted)}
.stat .value{font-size:clamp(24px,3vw,39px);font-weight:800;letter-spacing:-.07em;margin:10px 0 3px;white-space:nowrap}
.stat .note{font-size:10px;color:var(--muted)}
.mandatory-summary{padding:18px 0 21px;border-bottom:1px solid var(--line)}
.habit-summary{display:flex;justify-content:space-between;align-items:center;gap:18px;padding:17px 0 20px;border-bottom:1px solid var(--line)}
.habit-summary h2{margin:0;font-size:15px;line-height:1.1;text-transform:uppercase;letter-spacing:-.04em}
.habit-summary p{margin:5px 0 0;color:var(--muted);font-size:10px}
.habit-summary strong{font-size:23px;letter-spacing:-.05em;white-space:nowrap}
.mandatory-summary-head{display:flex;justify-content:space-between;align-items:end;gap:18px}
.mandatory-summary h2{margin:0;font-size:15px;line-height:1.1;text-transform:uppercase;letter-spacing:-.04em}
.mandatory-summary-head p{margin:5px 0 0;color:var(--muted);font-size:10px}
.mandatory-total{text-align:right;white-space:nowrap}
.mandatory-total span{display:block;font-size:9px;text-transform:uppercase;letter-spacing:.1em;color:var(--muted)}
.mandatory-total strong{display:block;margin-top:3px;font-size:23px;letter-spacing:-.05em}
@media(max-width:600px){.mandatory-summary-head{align-items:flex-start;flex-direction:column}.mandatory-total{text-align:left}}
.content-grid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(300px,.85fr);gap:28px;padding:0 0 20px}
.category-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
.category{border-bottom:1px solid var(--line);padding:17px 18px 16px 0;min-width:0}
.category:nth-child(odd){padding-right:18px;border-right:1px solid var(--softline)}
.category:nth-child(even){padding-left:18px}
.category-top{display:flex;justify-content:space-between;gap:10px;align-items:start}
.category-name{font-weight:700;font-size:13px}
.category-amount{font-size:12px;font-weight:700;white-space:nowrap}
.category-meta{display:flex;justify-content:space-between;gap:8px;margin:12px 0 7px;font-size:10px;color:var(--muted)}
.track{height:3px;background:rgba(0,0,0,.12);overflow:hidden}
.track span{display:block;height:100%;background:#111;max-width:100%}
/* category-detail-feature-v1 */
.side-stack{display:grid;align-content:start;gap:20px}
.category.clickable{cursor:pointer;transition:background .15s ease}
.category.clickable:hover,.category.clickable:focus-visible{background:rgba(255,255,255,.28);outline:none}
.category-open{font-size:9px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-top:4px}
.category-detail{display:none;margin-top:18px;border-top:1px solid var(--line)}
.category-detail.show{display:block}
.category-detail-head{display:flex;justify-content:space-between;align-items:end;gap:18px;padding:20px 0 14px;border-bottom:1px solid var(--line)}
.category-detail-head h3{margin:0;font-size:21px;line-height:1;text-transform:uppercase;letter-spacing:-.05em}
.category-detail-head p{margin:6px 0 0;color:var(--muted);font-size:10px}
.category-detail-total{text-align:right;white-space:nowrap}
.category-detail-total span{display:block;font-size:9px;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}
.category-detail-total strong{display:block;margin-top:3px;font-size:20px;letter-spacing:-.05em}
.category-detail-close{border:1px solid var(--ink);background:transparent;padding:8px 12px;font-size:9px;text-transform:uppercase;letter-spacing:.08em}
.category-expenses{display:grid}
.category-expense{display:grid;grid-template-columns:92px minmax(0,1fr) auto;gap:14px;align-items:start;padding:13px 0;border-bottom:1px solid var(--softline)}
.category-expense-date{font-size:10px;color:var(--muted)}
.category-expense-description{font-size:11px}
.category-expense-amount{font-size:11px;font-weight:700;white-space:nowrap}
@media(max-width:600px){.category-detail-head{align-items:flex-start;flex-direction:column}.category-detail-total{text-align:left}.category-expense{grid-template-columns:72px minmax(0,1fr) auto;gap:9px}.category-expense-amount{font-size:10px}}

.line-card{border:1px solid var(--line);padding:18px}
.line-card h3{margin:0 0 7px;font-size:14px;letter-spacing:-.03em;text-transform:uppercase}
.line-card .sub{margin:0 0 17px;font-size:11px;color:var(--muted)}
.metric-line{display:flex;justify-content:space-between;align-items:baseline;gap:12px;border-top:1px solid var(--softline);padding:10px 0;font-size:11px}
.metric-line strong{font-size:13px}
.action-layout{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;border-bottom:1px solid var(--line)}
.action-card{padding:20px 18px 22px 0;border-right:1px solid var(--line);margin-right:18px;min-width:0}
.action-card:last-child{border-right:0;margin-right:0}
.action-number{font-size:33px;line-height:1;letter-spacing:-.07em;margin-bottom:15px;font-weight:500}
.action-card h3{margin:0 0 8px;font-size:13px;text-transform:uppercase;letter-spacing:-.02em}
.action-card p{min-height:30px;margin:0 0 15px;color:var(--muted);font-size:10px}
.action-card .button{width:100%}
.payment-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 20px}
.payment-item{display:flex;justify-content:space-between;align-items:center;gap:14px;padding:15px 0;border-bottom:1px solid var(--line)}
.payment-item h4{margin:0 0 3px;font-size:12px}
.payment-item p{margin:0;font-size:10px;color:var(--muted)}
.status{display:inline-flex;border:1px solid var(--line);padding:4px 7px;font-size:9px;text-transform:uppercase;white-space:nowrap}
.status.paid{border-color:#677f72;color:#355c49}
.table-wrap{overflow:auto;border-bottom:1px solid var(--line)}
table{border-collapse:collapse;width:100%;min-width:610px;text-align:left}
th{padding:12px 10px 12px 0;font-size:9px;font-weight:500;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);border-bottom:1px solid var(--line)}
td{padding:13px 10px 13px 0;border-bottom:1px solid var(--softline);font-size:11px;vertical-align:top}
tbody tr:last-child td{border-bottom:0}
.right{text-align:right}
.type{font-size:9px;text-transform:uppercase;color:var(--muted)}
.positive{color:#264e3b}.negative{color:#6b3833}
.empty{padding:22px 0;color:var(--muted);font-size:11px}
.footer-wave{position:relative;margin-top:30px;min-height:155px;overflow:hidden;border-top:1px solid var(--line)}
.footer-wave svg{width:100%;height:170px;display:block}
.footer{display:flex;justify-content:space-between;gap:20px;align-items:center;padding:17px 0 30px;font-size:9px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted)}
.toast{position:fixed;right:20px;bottom:20px;z-index:30;max-width:calc(100% - 40px);width:360px;background:#111;color:#f5f5f2;padding:14px 16px;font-size:12px;display:none;box-shadow:0 5px 20px rgba(0,0,0,.12)}
.toast.show{display:block}
.loading{opacity:.5;pointer-events:none}
.overlay{position:fixed;inset:0;z-index:40;background:rgba(228,228,225,.97);display:none;align-items:center;justify-content:center;padding:22px}
.overlay.show{display:flex}
.login-box{width:min(430px,100%);border:1px solid var(--ink);padding:28px;background:var(--paper)}
.login-box .big{font-size:40px;letter-spacing:-.08em;line-height:.9;font-weight:900;text-transform:uppercase;margin:24px 0 15px}
.login-box p{font-size:12px;color:var(--muted);margin:0 0 20px}
.login-box form{display:grid;gap:12px}
.error{color:#6b3833;font-size:11px;min-height:16px}
@media(max-width:900px){.shell{padding:0 20px}.hero{min-height:310px}.wave{width:78%;opacity:.65}.content-grid{grid-template-columns:1fr}.side-stack{grid-template-columns:repeat(2,minmax(0,1fr))}.action-layout{grid-template-columns:repeat(2,minmax(0,1fr));row-gap:20px}.action-card:nth-child(2){border-right:0;margin-right:0}.action-card:nth-child(3){border-right:1px solid var(--line)}.action-card:nth-child(4){border-right:0;margin-right:0}}
@media(max-width:600px){.shell{padding:0 16px}.topbar{padding:16px 0;align-items:flex-start}.nav{gap:12px;justify-content:flex-end}.nav a{font-size:9px}.nav a:nth-child(n+3){display:none}.nav .logout{padding:7px 9px}.hero{padding-top:36px;min-height:305px}.hero h1{font-size:clamp(43px,13vw,68px);margin-top:23px}.wave{right:-24%;top:26px;width:105%;opacity:.48}.hero-bottom{align-items:start;flex-direction:column;gap:15px}.hero-bottom p{max-width:290px}.section-heading{align-items:flex-start;flex-direction:column;padding-top:22px}.section-heading h2{font-size:19px}.month-control{width:100%;justify-content:space-between}.month-control input{width:145px}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}.stat{margin:0;padding:15px 10px 16px 0;border-bottom:1px solid var(--line)}.stat:nth-child(2){margin:0;padding-left:12px;border-right:0}.stat:nth-child(3){padding-top:16px}.stat:nth-child(4){padding-left:12px;padding-top:16px;border-right:0}.stat .value{font-size:28px}.category-list{grid-template-columns:1fr}.category:nth-child(odd){padding-right:0;border-right:0}.category:nth-child(even){padding-left:0}.category{padding:15px 0}.side-stack{grid-template-columns:1fr}.action-layout{grid-template-columns:repeat(2,minmax(0,1fr));column-gap:14px}.action-card{padding:18px 0;border-right:0!important;margin:0!important}.action-card:nth-child(odd){padding-right:14px;border-right:1px solid var(--line)!important}.action-card h3{font-size:12px}.action-card p{min-height:0}.payment-list{grid-template-columns:1fr}.form-grid{grid-template-columns:1fr}.form-grid .wide{grid-column:auto}.footer{align-items:flex-start;flex-direction:column;gap:7px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}

/* Final responsive fixes: forms use the available width on phones. */
.home-shortcuts{display:none!important}
.bottom-nav{grid-template-columns:repeat(5,minmax(0,1fr))}
.bottom-nav button[data-view-target="more"]{display:none!important}
.operation-forms{grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;border-bottom:1px solid var(--line)}
.operation-forms .action-card{min-width:0;margin:0;padding:22px 20px 24px 0}
.operation-forms .action-card:first-child{border-right:1px solid var(--line);padding-right:26px}
.operation-forms .action-card:nth-child(2){border-right:0;margin:0;padding-right:0;padding-left:0}
.operation-forms .action-card .form-grid{grid-template-columns:minmax(0,1fr)}
.operation-forms .action-card .form-grid .wide{grid-column:auto}
@media(max-width:600px){
  .operation-forms{grid-template-columns:minmax(0,1fr);gap:0}
  .operation-forms .action-card{border-right:0!important;border-bottom:1px solid var(--line);padding:22px 0!important}
  .operation-forms .action-card .form-grid{grid-template-columns:minmax(0,1fr)}
}


.balance-edit-trigger{display:inline-flex;align-items:center;justify-content:center;margin-top:8px;padding:6px 9px;border:1px solid var(--ink);background:transparent;font-size:9px;text-transform:uppercase;letter-spacing:.06em}
.balance-edit-trigger:hover{background:var(--ink);color:var(--paper)}
.balance-edit-panel{display:none;padding:18px 0 22px;border-bottom:1px solid var(--line)}
.balance-edit-panel.show{display:block}
.balance-edit-panel .line-card{width:min(740px,100%);margin:0}
.balance-edit-panel .form-grid{margin-top:14px}


.operation-cancel{padding:7px 8px;font-size:9px;white-space:nowrap}

.month-end-notice{display:none;justify-content:space-between;align-items:center;gap:18px;margin:20px 0 0;padding:16px 18px;border:1px solid var(--ink);background:rgba(255,255,255,.28)}
.month-end-notice.show{display:flex}
.month-end-notice strong{display:block;font-size:12px;text-transform:uppercase}
.month-end-notice p{margin:4px 0 0;font-size:10px;color:var(--muted)}
.limit-editor{padding:20px 0 30px}
.limit-editor-head{display:flex;justify-content:space-between;align-items:end;gap:16px;padding:15px 0;border-bottom:1px solid var(--line)}
.limit-editor-head p{margin:0;color:var(--muted);font-size:11px}
.limit-rows{display:grid}
.limit-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(125px,170px) minmax(145px,190px);gap:14px;align-items:center;padding:13px 0;border-bottom:1px solid var(--softline)}
.limit-row-name{font-size:12px;font-weight:700}
.limit-row-previous{margin-top:4px;font-size:10px;color:var(--muted)}
.limit-row .form-field label{margin-bottom:4px}
.limit-row input{padding:10px 11px}
.limit-row .button{width:100%;padding:10px 8px}
.limit-total{display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:18px 0;border-top:1px solid var(--line);font-size:11px}
.limit-total strong{font-size:22px;letter-spacing:-.05em}
.limit-actions{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding-top:10px}
.limit-status{min-height:18px;margin-top:10px;color:var(--muted);font-size:10px}
@media(max-width:600px){
  .month-end-notice{align-items:flex-start;flex-direction:column}
  .limit-editor-head{align-items:flex-start;flex-direction:column}
  .limit-row{grid-template-columns:minmax(0,1fr) 112px;gap:8px 10px}
  .limit-row .button{grid-column:1/-1}
  .limit-row input{padding:10px 8px}
  .limit-total strong{font-size:19px}
}
.operation-cancel:hover{background:#6b3833;border-color:#6b3833;color:#fff}
@media(max-width:600px){#operationTable .operation-cancel{font-size:8px;padding:6px}}
@media(max-width:600px){.push-enable{padding:8px 7px;font-size:8px}.daily-reminder{align-items:flex-start;flex-direction:column}.daily-reminder-actions{width:100%}.daily-reminder-actions button{flex:1}}

/* Minimal monochrome interface: no decorative lines, waves or patterns. */
:root{
  --paper:#ffffff;--panel:#ffffff;--ink:#000000;--muted:#555555;
  --line:transparent;--softline:transparent;--white:#ffffff;
  --accent:#000000;--radius:0px;--shadow:none;
}
html,body,#appShell,main,.shell,.app-view{background:#fff!important;color:#000!important}
body{font-family:Arial,Helvetica,sans-serif}
*{box-shadow:none!important;border-radius:0!important}
.topbar,.hero,.section-heading,.home-shortcuts,.stats,.stat,.mandatory-summary,
.habit-summary,.payment-item,.table-wrap,.footer,.footer-wave,.footer-wave svg,
.line-card,.action-card,.category-list,.category-management,.limit-editor,
.balance-edit-panel,.category-detail,.savings-layout,.balance-layout{
  border:0!important;box-shadow:none!important;
}
.wave,.footer-wave,.footer-wave svg{display:none!important}
.hero{min-height:0!important;padding:34px 0 24px!important}
.hero h1{color:#000!important}
.hero-bottom p,.section-heading p,.stat .note,.payment-item p{color:#555!important}
.bottom-nav{
  background:#fff!important;border:0!important;box-shadow:none!important;
  backdrop-filter:none!important;
}
.bottom-nav button{border:0!important;background:#fff!important;color:#555!important}
.bottom-nav button.active{background:#000!important;color:#fff!important}
.bottom-nav button.active .tab-icon{color:#fff!important}
.bottom-nav button .tab-icon{display:none!important}
input,select,textarea{
  background:#fff!important;color:#000!important;border:1px solid #000!important;
  border-radius:0!important;
}
input:focus,select:focus,textarea:focus{outline:2px solid #000!important;outline-offset:2px}
.button,.pill,.nav .logout{
  border:0!important;border-radius:0!important;background:#000!important;color:#fff!important;
}
.button:hover,.pill:hover,.nav .logout:hover{background:#333!important;color:#fff!important}
.button.primary,.pill.primary{background:#000!important;color:#fff!important}
.status{border:0!important;background:#f0f0f0!important;color:#000!important}
.status.paid{background:#000!important;color:#fff!important}
.positive,.negative{color:#000!important}
.stat .label,.eyebrow,label,.type{color:#333!important}
.login-box{border:0!important;background:#fff!important}
.overlay{background:rgba(255,255,255,.98)!important}
.toast{background:#000!important;color:#fff!important;border:0!important}
.footer{display:none!important}
.credit-manager{padding:18px 0 26px}
.credit-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 34px}
.credit-card{padding:18px 0 22px;min-width:0;border:0!important}
.credit-card h3{margin:0 0 6px;font-size:17px;letter-spacing:-.04em;text-transform:uppercase}
.credit-card-meta{display:flex;flex-wrap:wrap;gap:8px 22px;color:#444;font-size:11px;margin:8px 0 14px}
.credit-card-meta strong{color:#000;font-weight:700}
.credit-card details{margin-top:12px}
.credit-card summary{cursor:pointer;font-size:10px;text-transform:uppercase;letter-spacing:.08em;font-weight:700}
.credit-edit-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:14px 0}
.credit-schedule{display:grid;grid-template-columns:1fr 110px auto;gap:10px;align-items:end;margin:12px 0}
.credit-schedule label,.credit-edit-grid label{font-size:9px}
.credit-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
.credit-create{padding:12px 0 26px}
.credit-create h3{margin:0 0 14px;font-size:16px;text-transform:uppercase}
.credit-notes{grid-column:1/-1}
.credit-list-empty{padding:18px 0;color:#555;font-size:12px}
@media(max-width:680px){
  .credit-grid{grid-template-columns:1fr;gap:10px}
  .credit-schedule{grid-template-columns:1fr 100px}
  .credit-schedule button{grid-column:1/-1}
  .credit-edit-grid{grid-template-columns:1fr 1fr}
}


/* Вертикальные разделители нижней навигации. */
.bottom-nav button + button{border-left:1px solid #000!important}

/* Компактная пробная компоновка */
.hero{min-height:0!important;padding:18px 0 12px!important;border:0!important}
.hero .eyebrow{font-size:9px}
.hero h1{font-size:clamp(25px,5vw,36px)!important;line-height:1!important;letter-spacing:-.06em!important;margin:12px 0 0!important}
.hero h1 span{display:inline!important;margin-left:7px;font-size:inherit!important;font-weight:400!important}
.hero-bottom{display:none!important}
.stats{grid-template-columns:repeat(4,minmax(0,1fr));gap:0;padding:10px 0;border:0!important}
.stat{padding:10px 10px 10px 0!important;margin:0 10px 0 0!important;border:0!important;border-right:1px solid #ddd!important}
.stat:last-child{border-right:0!important;margin-right:0!important}
.stat .value{font-size:clamp(18px,2.7vw,27px)!important;margin:5px 0 1px!important}
.stat .label{font-size:8px;letter-spacing:.04em}
.stat .note{font-size:9px}
.balance-edit-trigger{font-size:8px;padding:4px 6px}
.home-expense-summary{padding:16px 0 18px;border-top:1px solid #ddd;border-bottom:1px solid #ddd}
.home-expense-head{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:12px}
.home-expense-head h2{margin:0;font-size:15px;text-transform:uppercase;letter-spacing:-.04em}
.home-expense-head p{margin:3px 0 0;color:#666;font-size:10px}
.text-link{border:0;background:transparent;text-decoration:underline;text-underline-offset:3px;font-size:10px;white-space:nowrap;padding:6px 0}
.home-expense-content{display:grid;grid-template-columns:145px minmax(0,1fr);gap:20px;align-items:center}
.expense-donut{width:138px;height:138px;border-radius:50%!important;display:grid;place-items:center;position:relative}
.expense-donut:after{content:"";position:absolute;inset:23px;background:#fff;border-radius:50%}
.expense-donut-center{position:relative;z-index:1;display:grid;text-align:center;gap:2px;max-width:90px}
.expense-donut-center strong{font-size:14px;line-height:1.1;overflow-wrap:anywhere}
.expense-donut-center span{font-size:9px;color:#666}
.expense-legend{display:grid;gap:7px;min-width:0}
.expense-legend-row{display:grid;grid-template-columns:8px minmax(0,1fr) auto;gap:8px;align-items:center;font-size:10px}
.expense-legend-dot{width:8px;height:8px;border-radius:50%!important}
.expense-legend-name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.expense-legend-row strong{font-size:10px;white-space:nowrap}
.mandatory-summary,.habit-summary{padding:12px 0!important}
.mandatory-summary h2,.habit-summary h2{font-size:12px!important}
.mandatory-total strong,.habit-summary strong{font-size:18px!important}
.section-heading{padding:17px 0 9px!important}
.section-heading h2{font-size:17px!important}
.category-list{grid-template-columns:1fr!important}
.category,.category:nth-child(odd),.category:nth-child(even){padding:11px 0!important;border:0!important;border-bottom:1px solid #e5e5e5!important}
.category-open{display:none}
.category-meta{margin:6px 0 5px!important}
.category-settings{margin-top:16px;border-top:1px solid #ddd;border-bottom:1px solid #ddd}
.category-settings>summary{cursor:pointer;list-style:none;padding:13px 0;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.04em}
.category-settings>summary::-webkit-details-marker{display:none}
.category-settings>summary:after{content:"＋";float:right}
.category-settings[open]>summary:after{content:"−"}
.category-settings .section-heading{border:0!important}
.credit-grid{gap:8px 20px!important}
.credit-card{padding:11px 0!important;border-bottom:1px solid #ddd!important}
.credit-card h3{font-size:14px!important}
.credit-card-meta{gap:5px 12px!important;margin:5px 0 8px!important}
.credit-card details{margin-top:8px}
.payment-list{gap:0 14px}
.payment-item{padding:10px 0!important}
.savings-layout,.balance-layout{padding:12px 0!important}
.savings-layout .line-card{padding:14px 0!important}
.operation-forms{gap:14px!important}
.operation-forms .action-card{padding:14px 0!important}
#view-more .section-heading{padding:14px 0 8px!important}
.bottom-nav{border-top:1px solid #ddd!important}
.bottom-nav{padding:4px 6px calc(4px + env(safe-area-inset-bottom))!important}
.bottom-nav button{min-height:43px!important;padding:4px 2px 3px!important;gap:2px!important}
.bottom-nav button .tab-icon{font-size:15px!important}
.bottom-nav button .tab-label{font-size:8px!important}
@media(max-width:600px){
  .hero{padding:14px 0 8px!important}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr));}
  .stat{padding:10px 8px 10px 0!important;margin:0!important;border-right:1px solid #ddd!important;border-bottom:1px solid #eee!important}
  .stat:nth-child(2n){padding-left:10px!important;border-right:0!important}
  .stat .value{font-size:22px!important}
  .operation-forms{gap:0!important}
  .operation-forms .action-card{padding:14px 0!important}
}


/* Quiet Balance — restrained monochrome visual refresh */
:root{
 --paper:#fbfbfa;--panel:#ffffff;--ink:#242424;--muted:#777773;
 --line:rgba(25,25,25,.16);--softline:rgba(25,25,25,.085);
 --white:#fff;--accent:#d9d9d4;--radius:2px;--shadow:none
}
body{background:var(--paper);color:var(--ink);font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;font-size:14px;line-height:1.5}
.shell{max-width:1120px}
.topbar{padding:18px 0;border-bottom-color:var(--softline)}
.brand{font-size:13px;font-weight:650;letter-spacing:.025em}
.brand small{font-size:9px;letter-spacing:.13em;color:var(--muted)}
.hero{min-height:245px;padding:34px 0 22px;border-bottom-color:var(--softline)}
.hero h1{max-width:560px;margin:20px 0 15px;font-size:clamp(38px,6vw,72px);line-height:.96;letter-spacing:-.075em;font-weight:650}
.hero h1 span{font-weight:350;letter-spacing:-.065em}
.hero-bottom p{color:var(--muted)}
.wave{opacity:0!important}
.eyebrow,.section-heading p,.stat .label,.mandatory-total span,label{letter-spacing:.12em}
.section-heading{padding:23px 0 12px;border-bottom-color:var(--softline)}
.section-heading h2{font-size:18px;font-weight:600;letter-spacing:-.035em}
.stats{border-bottom-color:var(--softline)}
.stat{border-right-color:var(--softline)}
.stat .value{font-weight:600;letter-spacing:-.06em}
.category{border-bottom-color:var(--softline)}
.category:nth-child(odd){border-right-color:var(--softline)}
.category-name{font-weight:600}
.track{height:3px;background:#ededeb}
.track span{background:#555}
.line-card{border:1px solid var(--softline);background:#fff;padding:17px}
.line-card h3{font-weight:600}
.metric-line,.payment-item{border-top-color:var(--softline);border-bottom-color:var(--softline)}
.button,.pill{border-color:#bdbdb8;border-radius:2px;letter-spacing:.055em}
.button{padding:10px 13px}
.button.primary,.pill.primary{background:#292929;border-color:#292929;color:#fff}
.button:hover,.pill:hover{background:#ededeb;color:#222}
.button.primary:hover,.pill.primary:hover{background:#444;color:#fff}
input,select,textarea{border:1px solid #deded9;border-radius:2px;background:#fff;padding:11px 12px}
input:focus,select:focus,textarea:focus{border-color:#777;background:#fff}
.status{border-color:#d5d5d0}
.status.paid{border-color:#9ca99f;color:#53675a}
.bottom-nav{
 background:rgba(255,255,255,.97);border:1px solid #e3e3df;border-bottom:0;
 box-shadow:0 -3px 14px rgba(0,0,0,.025);backdrop-filter:blur(14px)
}
.bottom-nav button{border-top:2px solid transparent;color:#858580;font-size:9px}
.bottom-nav button+button{border-left:1px solid #ededeb}
.bottom-nav button.active{border-top-color:#333;background:transparent;color:#222;font-weight:650}
.bottom-nav button .tab-icon{color:inherit}
.toast{border-radius:3px;box-shadow:0 6px 24px rgba(0,0,0,.12)}
.overlay{background:rgba(250,250,249,.97)}
.login-box{border-color:#deded9;background:#fff;border-radius:3px}
.login-box .big{font-size:34px;font-weight:650;letter-spacing:-.07em}
.footer-wave{border-top-color:var(--softline)}
.footer-wave svg{opacity:.22}
@media(max-width:600px){
 .topbar{padding:15px 0}
 .hero{min-height:220px;padding:28px 0 18px}
 .hero h1{font-size:clamp(39px,11vw,58px);margin-top:17px}
 .wave{display:none}
 .section-heading{padding-top:20px}
 .stat{border-bottom-color:var(--softline)}
 .bottom-nav{padding-top:6px}
 .bottom-nav button{min-height:52px}
}


/* Larger, clearer figures in the home dashboard */
.stats .stat{padding-top:25px;padding-bottom:26px}
.stats .stat .label{font-size:10px;letter-spacing:.13em}
.stats .stat .value{font-size:clamp(31px,3.8vw,45px);line-height:1.05;margin:12px 0 6px;letter-spacing:-.065em}
.stats .stat .note{font-size:11px;line-height:1.4}
.stats .stat-main-balance .value{font-size:clamp(37px,4.4vw,52px)}
.stats .balance-edit-trigger{font-size:10px;padding:7px 11px;margin-top:10px}
@media(max-width:600px){
 .stats .stat{padding-top:20px;padding-bottom:21px}
 .stats .stat .label{font-size:10px;line-height:1.35;min-height:27px}
 .stats .stat .value{font-size:clamp(30px,8.5vw,38px);margin:10px 0 5px}
 .stats .stat-main-balance .value{font-size:clamp(36px,10vw,44px)}
 .stats .stat .note{font-size:10px}
 .stats .balance-edit-trigger{font-size:9px;margin-top:8px}
}


/* Quiet Balance refinements, family overview and operation search */
:root{--paper:#fff;--panel:#fff;--ink:#111;--muted:#707070;--line:#e7e7e7;--softline:#eeeeee;--white:#fff}
body{font-family:'Manrope',Arial,Helvetica,sans-serif}
button,input,select,textarea{font-family:inherit}
.family-total{padding:22px 0 24px;border-bottom:1px solid var(--line)}
.family-total-heading{display:flex;justify-content:space-between;align-items:end;gap:14px;margin-bottom:16px}
.family-total-heading h2{margin:0;font-size:15px;font-weight:700;letter-spacing:-.04em}
.family-total-heading p{margin:5px 0 0;color:var(--muted);font-size:10px}
.family-total-heading>span{font-size:10px;color:var(--muted)}
.family-total-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.family-total-grid>div{min-width:0;padding-right:14px;border-right:1px solid var(--line)}
.family-total-grid>div:last-child{border:0;padding-right:0}
.family-total-grid span{display:block;color:var(--muted);font-size:9px;letter-spacing:.08em;text-transform:uppercase}
.family-total-grid strong{display:block;margin-top:8px;font-size:clamp(17px,2.4vw,25px);font-weight:700;letter-spacing:-.055em;white-space:nowrap}
.operation-search{display:grid;grid-template-columns:minmax(0,1fr) 190px auto;gap:10px;align-items:center;padding:18px 0}
.operation-search input,.operation-search select{background:#fff;border:1px solid #e5e5e5;border-radius:3px;padding:11px 12px;font-size:11px}
.operation-search span{font-size:10px;color:var(--muted);white-space:nowrap}
.family-total .positive{color:#315d48}.family-total .negative{color:#76504b}
@media(max-width:600px){
 .family-total-grid{gap:10px}
 .family-total-grid>div{padding-right:7px}
 .family-total-grid strong{font-size:clamp(14px,4.2vw,19px);white-space:normal;overflow-wrap:anywhere}
 .family-total-heading{align-items:flex-start}
 .operation-search{grid-template-columns:minmax(0,1fr) 125px;gap:8px}
 .operation-search span{grid-column:1/-1}
}


.operation-edit-box{max-height:calc(100vh - 40px);overflow:auto}
.operation-edit-title{margin:18px 0;font-size:20px;letter-spacing:-.04em}
#operationEditForm{display:grid;gap:12px}
#operationEditForm .button{width:100%}
.operation-edit-trigger{padding:7px 9px;font-size:9px;white-space:nowrap;margin-right:5px}
.history-actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
@media(max-width:600px){#history{gap:10px}.history-actions{width:100%}#exportOperationsButton{width:100%}}
</style>
</head>
<body>
<div class="shell" id="appShell">
<header class="topbar">
  <div class="brand">FAM / BUDGET<small>СЕМЕЙНАЯ ФИНАНСОВАЯ СИСТЕМА</small></div>
  <nav class="nav" aria-label="Управление аккаунтом">
    <button class="logout push-enable" id="pushEnableButton" type="button" onclick="window.enablePushNotifications ? window.enablePushNotifications() : alert('Скрипт уведомлений не загрузился. Обнови страницу приложения.')">Включить уведомления</button>
    <button class="logout" id="logoutButton" type="button">Выйти ↗︎</button>
  </nav>
</header>
<main>
<section class="app-view active" data-view="home" id="view-home">
<section class="hero" id="overview">
  <div class="eyebrow">Личный финансовый кабинет / <span id="heroMonth">Текущий месяц</span></div>
  <svg class="wave" viewBox="0 0 680 300" fill="none" aria-hidden="true">
    <g stroke="#171715" stroke-width="1" opacity=".72">
      <path d="M0 155 C90 95 145 30 225 70 S340 230 415 150 S530 35 680 75"/>
      <path d="M0 161 C90 101 145 36 225 76 S340 236 415 156 S530 41 680 81"/>
      <path d="M0 167 C90 107 145 42 225 82 S340 242 415 162 S530 47 680 87"/>
      <path d="M0 173 C90 113 145 48 225 88 S340 248 415 168 S530 53 680 93"/>
      <path d="M0 179 C90 119 145 54 225 94 S340 254 415 174 S530 59 680 99"/>
      <path d="M0 185 C90 125 145 60 225 100 S340 260 415 180 S530 65 680 105"/>
      <path d="M0 191 C90 131 145 66 225 106 S340 266 415 186 S530 71 680 111"/>
      <path d="M0 197 C90 137 145 72 225 112 S340 272 415 192 S530 77 680 117"/>
      <path d="M0 203 C90 143 145 78 225 118 S340 278 415 198 S530 83 680 123"/>
      <path d="M0 209 C90 149 145 84 225 124 S340 284 415 204 S530 89 680 129"/>
      <path d="M0 215 C90 155 145 90 225 130 S340 290 415 210 S530 95 680 135"/>
      <path d="M0 221 C90 161 145 96 225 136 S340 296 415 216 S530 101 680 141"/>
      <path d="M0 227 C90 167 145 102 225 142 S340 302 415 222 S530 107 680 147"/>
      <path d="M0 233 C90 173 145 108 225 148 S340 308 415 228 S530 113 680 153"/>
      <path d="M0 239 C90 179 145 114 225 154 S340 314 415 234 S530 119 680 159"/>
      <path d="M0 245 C90 185 145 120 225 160 S340 320 415 240 S530 125 680 165"/>
      <path d="M0 251 C90 191 145 126 225 166 S340 326 415 246 S530 131 680 171"/>
      <path d="M0 257 C90 197 145 132 225 172 S340 332 415 252 S530 137 680 177"/>
      <path d="M0 263 C90 203 145 138 225 178 S340 338 415 258 S530 143 680 183"/>
      <path d="M0 269 C90 209 145 144 225 184 S340 344 415 264 S530 149 680 189"/>
      <path d="M0 275 C90 215 145 150 225 190 S340 350 415 270 S530 155 680 195"/>
      <path d="M0 281 C90 221 145 156 225 196 S340 356 415 276 S530 161 680 201"/>
      <path d="M0 287 C90 227 145 162 225 202 S340 362 415 282 S530 167 680 207"/>
    </g>
  </svg>
  <h1>Деньги<span>под контролем</span></h1>
  <div class="hero-bottom">
    <p>Один экран для реальных денег, категорий, обязательных платежей и накоплений. Данные сохраняются в общей базе семейного бюджета.</p>
    <button class="pill primary" type="button" data-view-target="operations">Управлять бюджетом ↘︎</button>
  </div>
</section>
<section class="month-end-notice" id="monthEndNotice" aria-live="polite">
  <div><strong>Сегодня последний день месяца</strong><p>Пора установить лимиты на <span id="monthEndNoticeMonth">следующий месяц</span>.</p></div>
  <button class="button primary" id="monthEndSetLimitsButton" type="button">Установить лимиты →</button>
</section>

<section class="stats" aria-label="Главные показатели">
  <div class="stat stat-main-balance"><div class="label">Реальные деньги</div><div class="value" id="mainBalance">—</div><div class="note">Основной счёт после копилки</div><button class="balance-edit-trigger" id="balanceEditButton" type="button" aria-expanded="false" aria-controls="balanceEditPanel" aria-label="Изменить реальные деньги">Изменить</button></div>
  <div class="stat"><div class="label">Накоплено</div><div class="value" id="savingsBalance">—</div><div class="note" id="savingsNote">Копилка</div></div>
  <div class="stat"><div class="label">Потрачено за месяц</div><div class="value" id="spentTotal">—</div><div class="note" id="spentNote">Все категории</div></div>
  <div class="stat"><div class="label">Обязательные платежи</div><div class="value" id="paymentsCount">—</div><div class="note" id="paymentsNote">За выбранный месяц</div></div>
</section>
<section class="mandatory-summary" aria-labelledby="mandatorySummaryTitle">
  <div class="mandatory-summary-head">
    <div>
      <h2 id="mandatorySummaryTitle">Кредиты, ипотека и коммуналка</h2>
      <p>Расходы за выбранный месяц — отдельно от бюджета на жизнь</p>
    </div>
    <div class="mandatory-total">
      <span>Всего обязательных платежей</span>
      <strong id="mandatoryTotal">—</strong>
    </div>
  </div>
</section>
<section class="habit-summary" aria-labelledby="habitSummaryTitle">
  <div>
    <h2 id="habitSummaryTitle">Вредные привычки</h2>
    <p>Алкоголь · Курение</p>
  </div>
  <strong id="badHabitsTotal">—</strong>
</section>
<section class="balance-edit-panel" id="balanceEditPanel" aria-label="Редактирование реального остатка">
  <div class="line-card">
    <h3>Изменить реальные деньги</h3>
    <p class="sub">Введи сумму, которая действительно есть на основном счёте. История доходов и расходов не изменится.</p>
    <form id="balanceForm" class="form-grid">
      <div class="form-field wide">
        <label for="balanceInput">Фактический остаток, ₽</label>
        <input id="balanceInput" type="number" min="0" step="0.01" placeholder="Укажи фактическую сумму" required>
      </div>
      <div class="form-field wide"><button class="button primary" type="submit">Сохранить остаток</button></div>
    </form>
    <div class="metric-line" style="margin-top:10px"><span>Последняя корректировка</span><strong id="lastAdjustment">—</strong></div>
  </div>
</section>
<section class="family-total" aria-labelledby="familyTotalTitle">
  <div class="family-total-heading"><div><h2 id="familyTotalTitle">Семейный итог</h2><p>Общий результат за выбранный месяц</p></div><span id="familyTotalMonth">—</span></div>
  <div class="family-total-grid">
    <div><span>Получено</span><strong id="familyIncome">—</strong></div>
    <div><span>Потрачено всего</span><strong id="familyExpenses">—</strong></div>
    <div><span>Разница за месяц</span><strong id="familyDifference">—</strong></div>
  </div>
</section>

</section>

<section class="app-view" data-view="categories" id="view-categories">
<section class="section-heading">
  <div><h2>Бюджет по категориям</h2><p>Фактические траты и месячные лимиты</p></div>
  <div class="month-control"><label for="monthPicker" style="margin:0">Месяц</label><input type="month" id="monthPicker" aria-label="Выбрать месяц категорий и лимитов"></div>
</section>
<section class="category-only">
<div class="category-list" id="categoryList"><div class="empty">Загружаю категории…</div></div>
<details class="category-management category-settings">
  <summary>Настройки категорий и лимитов</summary>
  <section class="section-heading">
    <div><h2>Добавить категорию</h2><p>Новая категория появится в списке расходов. Лимит задаётся для выбранного месяца.</p></div>
  </section>
  <form id="categoryCreateForm" class="form-grid" style="padding:18px 0 24px;border-bottom:1px solid var(--line)">
    <div class="form-field"><label for="newCategoryName">Название категории</label><input id="newCategoryName" type="text" maxlength="40" placeholder="Например, Подарки" required></div>
    <div class="form-field"><label for="newCategoryLimit">Лимит на месяц, ₽</label><input id="newCategoryLimit" type="number" min="0.01" max="1000000000" step="0.01" placeholder="Например, 3000" required></div>
    <div class="form-field wide"><button class="button primary" id="createCategoryButton" type="submit">Добавить категорию</button></div>
  </form>
  <section class="section-heading">
    <div><h2>Лимиты категорий</h2><p>Меняй суммы прямо здесь. Для прежней суммы нажми «Как в прошлом месяце».</p></div>
  </section>
  <section class="limit-editor">
    <div class="limit-editor-head"><p id="limitPreviousNote">Суммы прошлого месяца показаны под названиями категорий.</p></div>
    <div class="limit-rows" id="limitRows"><div class="empty">Загружаю лимиты…</div></div>
    <div class="limit-total"><span>Общая сумма лимитов</span><strong id="limitTotal">—</strong></div>
    <div class="limit-actions">
      <button class="button primary" id="saveLimitsButton" type="button">Сохранить лимиты</button>
      <span class="limit-status" id="limitStatus" aria-live="polite"></span>
    </div>
  </section>
</details>
<section class="category-detail" id="categoryDetail" aria-live="polite">
  <div class="category-detail-head">
    <div>
      <h3 id="categoryDetailTitle">Категория</h3>
      <p id="categoryDetailSubtitle">Расходы за выбранный месяц</p>
    </div>
    <div class="category-detail-total"><span>Потрачено</span><strong id="categoryDetailTotal">0 ₽</strong></div>
    <button class="category-detail-close" id="categoryDetailClose" type="button">Закрыть</button>
  </div>
  <div class="category-expenses" id="categoryExpenseList"><div class="empty">Расходов нет.</div></div>
</section>
</section>
</section>

<section class="app-view" data-view="credits" id="view-credits">
<section class="section-heading">
  <div><h2>Кредиты</h2><p>Кредитная карта, автокредит, ипотека и обязательные платежи. Здесь можно внести фактическую оплату.</p></div>
</section>
<section class="credit-manager">
  <div class="credit-grid" id="creditList"><div class="credit-list-empty">Загружаю кредиты…</div></div>
</section>
<section class="section-heading" id="payments">
  <div><h2>Обязательные платежи</h2><p>Выбери месяц, чтобы посмотреть и внести оплаты за него. Просроченные платежи остаются в своём месяце и не переносятся на следующий.</p></div>
  <div class="month-control"><input id="creditMonthPicker" type="month" aria-label="Месяц обязательных платежей"></div>
</section>
<section class="payment-list" id="paymentList"><div class="empty">Загружаю платежи…</div></section>
<section class="credit-create">
  <h3>Добавить кредит</h3>
  <form id="creditCreateForm" class="form-grid">
    <div class="form-field"><label for="creditName">Название кредита</label><input id="creditName" name="name" maxlength="80" placeholder="Например, Автокредит" required></div>
    <div class="form-field"><label for="creditMonthly">Ежемесячный платёж, ₽</label><input id="creditMonthly" name="monthly_payment" type="number" min="0.01" step="0.01" placeholder="Например, 15000" required></div>
    <div class="form-field"><label for="creditDay">Дата платежа</label><select id="creditDay" name="payment_day"><option value="1" >1-е число</option><option value="2" >2-е число</option><option value="3" >3-е число</option><option value="4" >4-е число</option><option value="5" >5-е число</option><option value="6" >6-е число</option><option value="7" >7-е число</option><option value="8" >8-е число</option><option value="9" >9-е число</option><option value="10" selected>10-е число</option><option value="11" >11-е число</option><option value="12" >12-е число</option><option value="13" >13-е число</option><option value="14" >14-е число</option><option value="15" >15-е число</option><option value="16" >16-е число</option><option value="17" >17-е число</option><option value="18" >18-е число</option><option value="19" >19-е число</option><option value="20" >20-е число</option><option value="21" >21-е число</option><option value="22" >22-е число</option><option value="23" >23-е число</option><option value="24" >24-е число</option><option value="25" >25-е число</option><option value="26" >26-е число</option><option value="27" >27-е число</option><option value="28" >28-е число</option><option value="29" >29-е число</option><option value="30" >30-е число</option><option value="31" >31-е число</option></select></div>
    <div class="form-field wide"><button class="button primary" type="submit">Добавить кредит</button></div>
  </form>
</section>

</section>

<section class="app-view" data-view="savings" id="view-savings">
<section class="section-heading">
  <div><h2>Копилка</h2><p>Ты сама выбираешь сумму для накоплений. Автоматически ничего не откладывается.</p></div>
</section>
<section class="savings-layout">
<div class="line-card">
      <h3>Копилка</h3><p class="sub">Пополняйте на выбранную вами сумму. Автоматический выбор суммы для этого действия не используется.</p>
      <div class="metric-line"><span>Накоплено всего</span><strong id="savingsAmountLarge">—</strong></div>
      <div class="metric-line"><span>Цель месяца</span><strong id="savingsTarget">—</strong></div>
      <div class="metric-line"><span>До цели осталось</span><strong id="savingsRemaining">—</strong></div>
      <form id="savingsForm" class="form-grid" style="margin-top:14px">
        <div class="form-field wide"><label for="savingsInput">Сколько отложить, ₽</label><input id="savingsInput" type="number" min="0.01" step="0.01" placeholder="Например, 5000" required></div>
        <div class="form-field wide"><button class="button primary" type="submit">Пополнить копилку +</button></div>
      </form>
      <div class="form-field wide" style="margin-top:16px;padding-top:14px;border-top:1px solid var(--line)">
        <button class="button" id="resetSavingsButton" type="button">Обнулить копилку</button>
        <p class="sub" style="margin:8px 0 0">Баланс станет 0 ₽. История пополнений сохранится, сумма вернётся в реальные деньги основного счёта.</p>
      </div>
    </div>
</section>
</section>

<section class="app-view" data-view="operations" id="view-operations">
<section class="section-heading">
  <div><h2>Операции</h2><p>Добавляй доходы и расходы в общую базу семейного бюджета.</p></div>
</section>
<section class="action-layout operation-forms">
  <article class="action-card">
    <div class="action-number">01</div><h3>Добавить расход</h3><p>Выбери категорию и укажи сумму траты.</p>
    <form id="expenseForm" class="form-grid">
      <div class="form-field wide"><label for="expenseAmount">Сумма, ₽</label><input id="expenseAmount" type="number" step="0.01" min="0.01" placeholder="599" required></div>
      <div class="form-field wide"><label for="expenseDate">Дата расхода</label><input id="expenseDate" type="date" required></div>
      <div class="form-field wide"><label for="expenseCategory">Категория</label><select id="expenseCategory" required><option value="">Загрузка…</option></select></div>
      <div class="form-field wide"><button class="button primary" type="submit">Записать расход</button></div>
    </form>
  </article>
  <article class="action-card">
    <div class="action-number">02</div><h3>Добавить доход</h3><p>Зарплата, аванс, кэшбэк или другой доход.</p>
    <form id="incomeForm" class="form-grid">
      <div class="form-field wide"><label for="incomeAmount">Сумма, ₽</label><input id="incomeAmount" type="number" min="0.01" step="0.01" placeholder="50000" required></div>
      <div class="form-field wide"><label for="incomeDate">Дата дохода</label><input id="incomeDate" type="date" required></div>
      <div class="form-field wide"><label for="incomeDescription">Источник дохода</label><input id="incomeDescription" maxlength="100" placeholder="Зарплата, кэшбэк…" required></div>
      <div class="form-field wide"><button class="button" type="submit">Записать доход</button></div>
    </form>
  </article>
</section>

<section class="history-shortcut">
  <button class="button" type="button" data-view-target="more">История доходов и расходов →</button>
</section>
</section>

<section class="app-view" data-view="more" id="view-more">
<section class="section-heading">
  <div><h2>История</h2><p>Все сохранённые доходы и расходы семейного бюджета.</p></div>
</section>
<section class="section-heading" id="history">
  <div><h2>История операций</h2><p>Доходы, расходы и назначения зафиксированных корректировок</p></div>
  <button class="button" id="exportOperationsButton" type="button">Экспорт в Excel ↓</button>
</section>
<section class="operation-search" aria-label="Поиск операций">
  <input id="operationSearchInput" type="search" placeholder="Поиск по описанию, категории или дате…" aria-label="Найти операцию">
  <select id="operationTypeFilter" aria-label="Тип операции"><option value="all">Все операции</option><option value="income">Только доходы</option><option value="expense">Только расходы</option></select>
  <span id="operationSearchCount" aria-live="polite"></span>
</section>
<div class="table-wrap">
<table>
<thead><tr><th>Дата</th><th>Операция</th><th>Описание</th><th>Категория / долг</th><th class="right">Сумма</th><th>Действие</th></tr></thead>
<tbody id="operationTable"><tr><td colspan="6" class="empty">Загружаю историю…</td></tr></tbody>
</table>
</div>
<section class="section-heading">
  <div><h2>Корректировки остатка</h2><p>Отдельная история правок реальных денег. Не влияет на статистику доходов и расходов.</p></div>
</section>
<div class="table-wrap">
<table>
<thead><tr><th>Когда</th><th>Причина</th><th>Было</th><th>Стало</th><th class="right">Разница</th></tr></thead>
<tbody id="adjustmentTable"><tr><td colspan="5" class="empty">Нет корректировок</td></tr></tbody>
</table>
</div>

</section>
</main>
<nav class="bottom-nav" id="bottomNav" aria-label="Разделы приложения">
  <button class="active" type="button" data-view-target="home" aria-current="page"><span class="tab-icon">⌂</span><span class="tab-label">Главная</span></button>
  <button type="button" data-view-target="categories"><span class="tab-icon">▦</span><span class="tab-label">Категории</span></button>
  <button type="button" data-view-target="credits"><span class="tab-icon">₽</span><span class="tab-label">Кредиты</span></button>
  <button type="button" data-view-target="savings"><span class="tab-icon">◉</span><span class="tab-label">Копилка</span></button>
  <button type="button" data-view-target="operations"><span class="tab-icon">＋</span><span class="tab-label">Операции</span></button>
</nav>
<div class="footer-wave" aria-hidden="true">
<svg viewBox="0 0 1200 170" preserveAspectRatio="none" fill="none">
<defs><linearGradient id="waveTint" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#111"/><stop offset=".53" stop-color="#8caaa3"/><stop offset="1" stop-color="#a9a1bc"/></linearGradient></defs>
<g stroke="url(#waveTint)" stroke-width="1" opacity=".8">
<path d="M0 48 C130 40 170 130 310 90 S510 10 650 75 S850 145 980 82 S1110 45 1200 60"/>
<path d="M0 54 C130 46 170 136 310 96 S510 16 650 81 S850 151 980 88 S1110 51 1200 66"/>
<path d="M0 60 C130 52 170 142 310 102 S510 22 650 87 S850 157 980 94 S1110 57 1200 72"/>
<path d="M0 66 C130 58 170 148 310 108 S510 28 650 93 S850 163 980 100 S1110 63 1200 78"/>
<path d="M0 72 C130 64 170 154 310 114 S510 34 650 99 S850 169 980 106 S1110 69 1200 84"/>
<path d="M0 78 C130 70 170 160 310 120 S510 40 650 105 S850 175 980 112 S1110 75 1200 90"/>
<path d="M0 84 C130 76 170 166 310 126 S510 46 650 111 S850 181 980 118 S1110 81 1200 96"/>
<path d="M0 90 C130 82 170 172 310 132 S510 52 650 117 S850 187 980 124 S1110 87 1200 102"/>
<path d="M0 96 C130 88 170 178 310 138 S510 58 650 123 S850 193 980 130 S1110 93 1200 108"/>
<path d="M0 102 C130 94 170 184 310 144 S510 64 650 129 S850 199 980 136 S1110 99 1200 114"/>
<path d="M0 108 C130 100 170 190 310 150 S510 70 650 135 S850 205 980 142 S1110 105 1200 120"/>
<path d="M0 114 C130 106 170 196 310 156 S510 76 650 141 S850 211 980 148 S1110 111 1200 126"/>
</g></svg>
</div>
<footer class="footer shell"><span>FAM / BUDGET — СЕМЕЙНЫЙ БЮДЖЕТ</span><span>Данные сохранены в общей базе Cloudflare D1</span></footer>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<div class="overlay" id="operationEditOverlay" aria-hidden="true">
  <div class="login-box operation-edit-box">
    <div class="eyebrow">ИЗМЕНЕНИЕ ЗАПИСИ</div>
    <h2 class="operation-edit-title">Редактировать расход</h2>
    <form id="operationEditForm">
      <input id="editOperationId" type="hidden">
      <div><label for="editOperationAmount">Сумма, ₽</label><input id="editOperationAmount" type="number" min="0.01" step="0.01" required></div>
      <div><label for="editOperationDate">Дата</label><input id="editOperationDate" type="date" required></div>
      <div><label for="editOperationCategory">Категория</label><select id="editOperationCategory" required></select></div>
      <div><label for="editOperationDescription">Описание</label><input id="editOperationDescription" maxlength="200" placeholder="Необязательно"></div>
      <button class="button primary" type="submit">Сохранить изменения</button>
      <button class="button" id="closeOperationEditButton" type="button">Закрыть</button>
      <div class="error" id="operationEditError" aria-live="polite"></div>
    </form>
  </div>
</div>
<div class="overlay" id="loginOverlay">
  <div class="login-box">
    <div class="eyebrow">FAM / BUDGET — ДОСТУП ДЛЯ СЕМЬИ</div>
    <div class="big">Деньги<br>под контролем</div>
    <p id="loginMessage">Введи пароль веб-приложения, чтобы открыть семейный бюджет.</p>
    <form id="loginForm">
      <div><label for="passwordInput">Пароль</label><input id="passwordInput" type="password" autocomplete="current-password" required></div>
      <button class="button primary" type="submit">Войти в бюджет →</button>
      <div class="error" id="loginError"></div>
    </form>
  </div>
</div>
<script>
(function(){
'use strict';
var state = {data:null, month:'', busy:false, categoryRequestId:0, refreshVersion:0, limitRequestId:0, limits:null, operations:[], operationQuery:'', operationType:'all'};
var $ = function(id){return document.getElementById(id);};
var numberFormat = new Intl.NumberFormat('ru-RU',{minimumFractionDigits:0,maximumFractionDigits:2});
function money(value){return numberFormat.format(Number(value||0))+' ₽';}
function escapeHtml(value){return String(value==null?'':value).replace(/[&<>"']/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch];});}
function showToast(message){var toast=$('toast');toast.textContent=message;toast.classList.add('show');window.setTimeout(function(){toast.classList.remove('show');},4200);}
function setBusy(value){state.busy=value;$('appShell').classList.toggle('loading',value);}
async function api(path, options){
  var config=options||{};
  config.credentials='same-origin';
  config.headers=Object.assign({'Content-Type':'application/json'},config.headers||{});
  var response;
  try{response=await fetch(path,config);}catch(e){throw new Error('Не удалось подключиться к приложению. Проверь интернет.');}
  var payload={};
  try{payload=await response.json();}catch(e){}
  if(response.status===401&&payload.unauthorized){$('loginOverlay').classList.add('show');throw new Error('Нужно войти заново.');}
  if(!response.ok){
    if(response.status===503&&payload.password_configured===false){$('loginOverlay').classList.add('show');$('loginMessage').textContent=payload.error||'Пароль веб-приложения не настроен.';$('loginForm').style.display='none';}
    throw new Error(payload.error||'Запрос не выполнен.');
  }
  return payload;
}

function urlBase64ToUint8Array(base64String){
  var padding='='.repeat((4-base64String.length%4)%4);
  var base64=(base64String+padding).replace(/-/g,'+').replace(/_/g,'/');
  var raw=window.atob(base64), output=new Uint8Array(raw.length);
  for(var i=0;i<raw.length;i++)output[i]=raw.charCodeAt(i);
  return output;
}
function currentMonth(){return new Date().toISOString().slice(0,7);}
 async function enablePushNotifications(){
   var button=$('pushEnableButton');
   if(!('serviceWorker' in navigator)||!('PushManager' in window)||!('Notification' in window)){
     showToast('Этот браузер не поддерживает push-уведомления. На iPhone открой приложение с иконки на экране «Домой».');
     return;
   }
   if(/iPhone|iPad|iPod/.test(navigator.userAgent)&&!window.navigator.standalone&&!window.matchMedia('(display-mode: standalone)').matches){
     showToast('На iPhone сначала добавь приложение на экран «Домой», затем открой его оттуда и включи уведомления.');
     return;
   }
   button.disabled=true;
   try{
     var permission=Notification.permission;
     if(permission==='default')permission=await Notification.requestPermission();
     if(permission!=='granted'){
       showToast(permission==='denied'?'Уведомления запрещены в настройках браузера. Разреши их для семейного бюджета.':'Разрешение на уведомления не получено.');
       return;
     }
     // Локальное уведомление — только дополнительная проверка. Его ошибка
     // не должна блокировать создание push-подписки и тестовую отправку.
     showToast('Разрешение получено. Подключаю уведомления…');
     var registration;
     try{
       registration=await navigator.serviceWorker.register('/service-worker.js',{scope:'/'});
       registration=await navigator.serviceWorker.ready;
     }catch(swError){
       throw new Error('iPhone разрешил уведомления, но Service Worker не запустился: '+(swError.message||swError));
     }
     if(!registration||!registration.pushManager){
       throw new Error('Service Worker запустился, но PushManager недоступен в этой версии приложения.');
     }
     try{
       await registration.showNotification('Проверка уведомлений', {
         body:'Локальная проверка выполнена.',
         tag:'family-budget-permission-check',
         icon:'/apple-touch-icon.png'
       });
     }catch(localNotificationError){
       // Не прерываем удалённую push-настройку из-за локального показа.
     }
     showToast('Разрешение есть. Проверяю серверную отправку…');
     var config=await api('/api/push/config');
     var subscription=await registration.pushManager.getSubscription();
     if(!subscription){
       subscription=await registration.pushManager.subscribe({
         userVisibleOnly:true,
         applicationServerKey:urlBase64ToUint8Array(config.public_key)
       });
     }
     await api('/api/push/subscribe',{method:'POST',body:JSON.stringify({
       subscription:subscription.toJSON(),
       user_agent:navigator.userAgent
     })});
     var test=await api('/api/push/test',{method:'POST',body:'{}'});
     if(test.status==='accepted'&&Number(test.delivered||0)>0){
       button.textContent='Уведомления включены';
       window.alert('Сервер принял тестовую push-отправку ('+test.delivered+' устройство). Если отдельное уведомление не появилось, значит проблема уже на стороне доставки iPhone.');
     }else if(test.status==='no_subscriptions'){
       window.alert('Сервер ответил: подписок нет. Браузерную подписку не удалось сохранить.');
     }else if(test.status==='missing_key'){
       window.alert('Подписка сохранена, но в Cloudflare отсутствует секрет WEB_PUSH_PRIVATE_JWK.');
     }else if(test.status==='invalid_key'){
       window.alert('Подписка сохранена, но секрет WEB_PUSH_PRIVATE_JWK в Cloudflare имеет неверный формат.');
     }else if(test.status==='key_mismatch'){
       window.alert('Подписка сохранена, но приватный VAPID-ключ в Cloudflare не соответствует публичному ключу приложения.');
     }else{
       var detail=(test.results||[]).map(function(item){
         return 'HTTP '+(item.http_status||'—')+(item.error_type?' / '+item.error_type:'')+(item.error_detail?' / '+item.error_detail:'');
       }).join('; ');
       window.alert('Подписка сохранена, но сервер не смог доставить тестовое уведомление. '+(detail||'Сервер не вернул подробностей.'));
     }
   }catch(error){
     window.alert('Ошибка подключения уведомлений: '+(error.message||'неизвестная ошибка'));
   }finally{
     button.disabled=false;
   }
 }
window.enablePushNotifications=enablePushNotifications;
function showLogin(){ $('loginOverlay').classList.add('show'); $('loginError').textContent=''; }

function showView(viewName){
  var allowed=['home','categories','credits','savings','operations','more'];
  if(allowed.indexOf(viewName)<0)viewName='home';
  Array.prototype.forEach.call(document.querySelectorAll('.app-view'),function(view){
    var active=view.getAttribute('data-view')===viewName;
    view.classList.toggle('active',active);
    view.setAttribute('aria-hidden',active?'false':'true');
  });
  Array.prototype.forEach.call($('bottomNav').querySelectorAll('[data-view-target]'),function(button){
    var active=button.getAttribute('data-view-target')===viewName;
    button.classList.toggle('active',active);
    if(active)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');
  });
  window.scrollTo({top:0,behavior:'auto'});
  if(viewName==='categories')loadLimitEditor($('monthPicker').value);
  if(viewName==='credits'){loadCredits().catch(function(error){showToast(error.message);});loadCreditPayments($('creditMonthPicker').value).catch(function(error){showToast(error.message);});}
}
function fillCategories(categories){
  $('expenseCategory').innerHTML='<option value="">Выбрать категорию</option>'+categories.map(function(c){return '<option value="'+escapeHtml(c.name)+'">'+escapeHtml(c.name)+'</option>';}).join('');
}
function render(data){
  state.data=data;state.month=data.month;
  var r=data.report,b=data.budget;
  $('monthPicker').value=data.month;
  $('heroMonth').textContent=data.month;
  $('mainBalance').textContent=money(r.main_account);
  $('savingsBalance').textContent=money(r.savings_balance);
  $('savingsNote').textContent='Отложено за месяц: '+money(r.monthly_savings);
  $('spentTotal').textContent=money(r.life_expenses);
  $('spentNote').textContent='Лимит бюджета: '+money(r.life_budget);
  $('mandatoryTotal').textContent=money(r.mandatory_expenses);
  $('familyTotalMonth').textContent=monthLabel(data.month);
  $('familyIncome').textContent=money(r.month_income||0);
  $('familyExpenses').textContent=money(r.month_expenses||0);
  var familyDifference=Number(r.month_income||0)-Number(r.month_expenses||0);
  $('familyDifference').textContent=(familyDifference>0?'+':familyDifference<0?'−':'')+money(Math.abs(familyDifference));
  $('familyDifference').classList.toggle('negative',familyDifference<0);
  $('familyDifference').classList.toggle('positive',familyDifference>0);
  $('badHabitsTotal').textContent=money(r.bad_habits_expenses||0);
  var pending=data.payments.filter(function(p){return p.status!=='paid';}).length;
  $('paymentsCount').textContent=String(pending);
  $('paymentsNote').textContent='Не оплачено · всего '+data.payments.length;
  $('savingsAmountLarge').textContent=money(r.savings_balance);
  $('savingsTarget').textContent=money(r.savings_target);
  $('savingsRemaining').textContent=money(r.savings_remaining);
  var actualBalance=Number(r.main_account);
  $('balanceInput').value=Number.isFinite(actualBalance)&&actualBalance>=0?actualBalance.toFixed(2):'';
  $('balanceInput').placeholder=Number.isFinite(actualBalance)&&actualBalance<0?'Укажи фактическую сумму':'Например, 3264.99';
  $('lastAdjustment').textContent=data.adjustments.length?money(data.adjustments[0].target_balance):'Не менялся';
  fillCategories(r.categories||[]);
  renderCategories(r.categories||[]);
  // Credits have an independent month selector and load their own payment list.
  renderOperations(data.operations||[]);
  renderAdjustments(data.adjustments||[]);
}
function renderCategories(categories){
  if(!categories.length){$('categoryList').innerHTML='<div class="empty">Категории не найдены.</div>';return;}
  $('categoryList').innerHTML=categories.map(function(c){
    var limit=Number(c.limit||0),spent=Number(c.spent||0),allocated=Number(c.allocated||0);
    var noLimit=Boolean(c.no_limit);
    var progress=limit>0?Math.min(100,spent/limit*100):0;
    var amountText=noLimit?money(spent)+' / —':money(spent)+' / '+money(limit);
    var metaText='';
    var track=noLimit?'':'<div class="track"><span style="width:'+progress.toFixed(2)+'%"></span></div>';
    return '<article class="category clickable" role="button" tabindex="0" data-category-name="'+escapeHtml(c.name)+'"><div class="category-top"><div><div class="category-name">'+escapeHtml(c.name)+'</div><div class="category-open">Открыть расходы →</div></div><div class="category-amount">'+amountText+'</div></div><div class="category-meta">'+metaText+'</div>'+track+'</article>';
  }).join('');
  Array.prototype.forEach.call($('categoryList').querySelectorAll('[data-category-name]'),function(card){
    var open=function(){renderCategoryDetail(card.getAttribute('data-category-name'));};
    card.addEventListener('click',open);
    card.addEventListener('keydown',function(event){if(event.key==='Enter'||event.key===' '){event.preventDefault();open();}});
  });
  renderCategoryDetail('');
}
async function renderCategoryDetail(categoryName){
  var detail=$('categoryDetail');
  var requestId=++state.categoryRequestId;
  if(!categoryName){detail.classList.remove('show');return;}
  var selectedMonth=String(state.month||'');
  $('categoryDetailTitle').textContent=categoryName;
  $('categoryDetailSubtitle').textContent='Расходы за '+selectedMonth.replace('-', ' / ');
  $('categoryDetailTotal').textContent='Загрузка…';
  $('categoryExpenseList').innerHTML='<div class="empty">Загружаю все расходы категории…</div>';
  detail.classList.add('show');
  window.requestAnimationFrame(function(){detail.scrollIntoView({behavior:'smooth',block:'start'});});
  try{
    var path='/api/category-expenses?category='+encodeURIComponent(categoryName)+'&month='+encodeURIComponent(selectedMonth);
    var result=await api(path,{method:'GET',headers:{}});
    if(requestId!==state.categoryRequestId||selectedMonth!==String(state.month||''))return;
    var items=result.operations||[];
    $('categoryDetailTotal').textContent=money(result.total);
    $('categoryExpenseList').innerHTML=items.length?items.map(function(item){
      var date=String(item.operation_date||'').split('-');
      var dateText=date.length===3?date[2]+'.'+date[1]+'.'+date[0]:String(item.operation_date||'');
      var description=item.description||'Без описания';
      return '<div class="category-expense"><div class="category-expense-date">'+escapeHtml(dateText)+'</div><div class="category-expense-description">'+escapeHtml(description)+'</div><div class="category-expense-amount">−'+money(item.amount)+'</div></div>';
    }).join(''):'<div class="empty">В этой категории за выбранный месяц расходов нет.</div>';
  }catch(error){
    if(requestId!==state.categoryRequestId)return;
    $('categoryDetailTotal').textContent='—';
    $('categoryExpenseList').innerHTML='<div class="empty">Не удалось загрузить расходы. Попробуй ещё раз.</div>';
    showToast(error.message);
  }
}
function renderCredits(credits){
  if(!credits.length){
    $('creditList').innerHTML='<div class="credit-list-empty">Кредитов пока нет. Добавь первый кредит ниже.</div>';
    return;
  }
  $('creditList').innerHTML=credits.map(function(c){
    var schedules=(c.schedules||[]).map(function(s){
      return '<form class="credit-schedule" data-credit-schedule="'+Number(s.id)+'" data-credit-id="'+Number(c.id)+'">'+
        '<div class="form-field"><label>Ежемесячный платёж, ₽</label><input name="monthly_payment" type="number" min="0.01" step="0.01" value="'+Number(s.monthly_payment||0)+'" required></div>'+
        '<div class="form-field"><label>День платежа</label><select name="payment_day">'+Array.from({length:31},function(_,i){var day=i+1;return '<option value="'+day+'" '+(day===Number(s.payment_day)?'selected':'')+'>'+day+'-е</option>';}).join('')+'</select></div>'+
        '<button class="button" type="submit">Сохранить</button><button class="button" type="button" data-credit-schedule-delete="'+Number(s.id)+'">Убрать дату</button></form>';
    }).join('');
    var rate=c.interest_rate==null?'—':numberFormat.format(Number(c.interest_rate))+'%';
    return '<article class="credit-card"><h3>'+escapeHtml(c.name)+'</h3>'+
      '<div class="credit-card-meta"><span>'+escapeHtml(c.lender||'Банк не указан')+'</span>'+
      '<span>Остаток: <strong>'+(c.remaining_balance==null?'Не указан':money(c.remaining_balance))+'</strong></span>'+
      '<span>Сумма кредита: <strong>'+(c.original_amount==null?'Не указана':money(c.original_amount))+'</strong></span>'+
      '<span>Ставка: <strong>'+rate+'</strong></span></div>'+
      '<details><summary>Настроить кредит и платежи</summary>'+
      '<form class="credit-edit-grid" data-credit-details="'+Number(c.id)+'">'+
      '<div class="form-field"><label>Банк / организация</label><input name="lender" maxlength="80" value="'+escapeHtml(c.lender||'')+'"></div>'+
      '<div class="form-field"><label>Сумма кредита, ₽</label><input name="original_amount" type="number" min="0" step="0.01" value="'+(c.original_amount==null?'':Number(c.original_amount))+'"></div>'+
      '<div class="form-field"><label>Остаток долга, ₽</label><input name="remaining_balance" type="number" min="0" step="0.01" value="'+(c.remaining_balance==null?'':Number(c.remaining_balance))+'"></div>'+
      '<div class="form-field"><label>Ставка, %</label><input name="interest_rate" type="number" min="0" max="100" step="0.01" value="'+(c.interest_rate==null?'':Number(c.interest_rate))+'"></div>'+
      '<div class="form-field credit-notes"><label>Комментарий</label><input name="notes" maxlength="300" value="'+escapeHtml(c.notes||'')+'"></div>'+
      '<div class="form-field wide"><button class="button primary" type="submit">Сохранить данные кредита</button></div></form>'+
      '<div><label>График ежемесячных платежей</label>'+(schedules||'<div class="credit-list-empty">График пока не задан.</div>')+'</div>'+
      '<form class="credit-schedule" data-credit-new-schedule="'+Number(c.id)+'">'+
      '<div class="form-field"><label>Добавить платёж, ₽</label><input name="monthly_payment" type="number" min="0.01" step="0.01" placeholder="Сумма" required></div>'+
      '<div class="form-field"><label>День платежа</label><select name="payment_day">'+Array.from({length:31},function(_,i){return '<option value="'+(i+1)+'">'+(i+1)+'-е</option>';}).join('')+'</select></div>'+
      '<button class="button" type="submit">Добавить дату</button></form>'+
      '<div class="credit-actions"><button class="button" type="button" data-credit-delete="'+Number(c.id)+'">Удалить кредит</button></div>'+
      '</details></article>';
  }).join('');
}
async function loadCredits(){
  $('creditList').innerHTML='<div class="credit-list-empty">Загружаю кредиты…</div>';
  try{
    var data=await api('/api/credits',{method:'GET',headers:{}});
    renderCredits(data.credits||[]);
  }catch(error){
    $('creditList').innerHTML='';
  }
}
function initCreditForms(){
  $('creditCreateForm').addEventListener('submit',async function(event){
    event.preventDefault();
    var form=event.currentTarget;
    var value=function(name){return form.querySelector('[name="'+name+'"]').value;};
    try{
      setBusy(true);
      await api('/api/credits',{method:'POST',body:JSON.stringify({
        name:value('name'),
        monthly_payment:value('monthly_payment'),payment_day:value('payment_day')
      })});
      form.reset();$('creditDay').value='10';
      await loadCredits();await loadCreditPayments($('creditMonthPicker').value);await reload();
      showToast('Кредит добавлен.');
    }catch(error){showToast(error.message);}
    finally{setBusy(false);}
  });
  $('creditList').addEventListener('submit',async function(event){
    var form=event.target;
    if(!form.matches('[data-credit-details],[data-credit-schedule],[data-credit-new-schedule]'))return;
    event.preventDefault();
    var value=function(name){var field=form.querySelector('[name="'+name+'"]');return field?field.value:'';};
    try{
      setBusy(true);
      if(form.hasAttribute('data-credit-details')){
        await api('/api/credits/update',{method:'POST',body:JSON.stringify({
          credit_id:Number(form.getAttribute('data-credit-details')),lender:value('lender'),
          original_amount:value('original_amount'),remaining_balance:value('remaining_balance'),
          interest_rate:value('interest_rate'),notes:value('notes')
        })});
      }else{
        await api('/api/credits/schedule',{method:'POST',body:JSON.stringify({
          credit_id:Number(form.getAttribute('data-credit-id')||form.getAttribute('data-credit-new-schedule')),
          schedule_id:form.getAttribute('data-credit-schedule')||undefined,
          monthly_payment:value('monthly_payment'),payment_day:value('payment_day')
        })});
      }
      await loadCredits();await loadCreditPayments($('creditMonthPicker').value);await reload();
      showToast('Изменения сохранены.');
    }catch(error){showToast(error.message);}
    finally{setBusy(false);}
  });
  $('creditList').addEventListener('click',async function(event){
    var scheduleButton=event.target.closest('[data-credit-schedule-delete]');
    if(scheduleButton){
      if(!window.confirm('Убрать этот ежемесячный платёж из графика? Уже оплаченные записи сохранятся.'))return;
      try{
        setBusy(true);
        await api('/api/credits/schedule/delete',{method:'POST',body:JSON.stringify({schedule_id:Number(scheduleButton.getAttribute('data-credit-schedule-delete'))})});
        await loadCredits();await loadCreditPayments($('creditMonthPicker').value);await reload();
        showToast('Платёж удалён из графика.');
      }catch(error){showToast(error.message);}
      finally{setBusy(false);}
      return;
    }
    var button=event.target.closest('[data-credit-delete]');
    if(!button)return;
    if(!window.confirm('Удалить этот кредит из списка? История уже внесённых платежей сохранится.'))return;
    try{
      setBusy(true);
      await api('/api/credits/delete',{method:'POST',body:JSON.stringify({credit_id:Number(button.getAttribute('data-credit-delete'))})});
      await loadCredits();await loadCreditPayments($('creditMonthPicker').value);await reload();
      showToast('Кредит удалён.');
    }catch(error){showToast(error.message);}
    finally{setBusy(false);}
  });
}
function renderPayments(payments){
  if(!payments.length){$('paymentList').innerHTML='<div class="empty">В базе нет обязательных платежей за выбранный месяц.</div>';return;}
  $('paymentList').innerHTML=payments.map(function(p){
    var dateText=p.planned_day?(p.event_date||''):'';
    if(p.planned_day){var bits=String(dateText).split('-');dateText=(bits.length===3?bits[2]+'.'+bits[1]:dateText);}
    var paid=p.status==='paid';
    return '<article class="payment-item"><div><h4>'+escapeHtml(p.payment_name)+'</h4><p>'+escapeHtml(dateText)+' · План '+money(p.planned_amount)+(paid?' · Факт '+money(p.actual_amount):'')+'</p></div><div style="text-align:right;display:grid;justify-items:end;gap:7px"><span class="status '+(paid?'paid':'')+'">'+(paid?'Оплачено':'Ожидает оплаты')+'</span>'+(paid?'':'<button class="button" type="button" data-payment="'+Number(p.id)+'" data-payment-name="'+escapeHtml(p.payment_name)+'" data-payment-date="'+escapeHtml(p.planned_day?(p.event_date||''):'')+'">Записать оплату</button>')+'</div></article>';
  }).join('');
  Array.prototype.forEach.call($('paymentList').querySelectorAll('[data-payment]'),function(button){
    button.addEventListener('click',async function(){
      var raw=window.prompt('Фактическая сумма платежа «'+button.getAttribute('data-payment-name')+'», ₽');
      if(raw===null)return;
      var amount=Number(String(raw).replace(/\s/g,'').replace(',','.'));
      if(!Number.isFinite(amount)||amount<=0){showToast('Введи корректную сумму больше нуля.');return;}
      var defaultDate=button.getAttribute('data-payment-date')||moscowToday();
      var operationDate=window.prompt('Дата фактической оплаты (ГГГГ-ММ-ДД)',defaultDate);
      if(operationDate===null)return;
      if(!/^\d{4}-\d{2}-\d{2}$/.test(operationDate)){showToast('Укажи дату в формате ГГГГ-ММ-ДД.');return;}
      try{
        setBusy(true);
        await api('/api/payment',{method:'POST',body:JSON.stringify({payment_id:Number(button.getAttribute('data-payment')),amount:amount,operation_date:operationDate})});
        await loadCreditPayments($('creditMonthPicker').value);
        await reload();
        showToast('Платёж записан.');
      }catch(error){showToast(error.message);}
      finally{setBusy(false);}
    });
  });
}
async function loadCreditPayments(month){
  var selected=month||$('creditMonthPicker').value||moscowToday().slice(0,7);
  $('creditMonthPicker').value=selected;
  $('paymentList').innerHTML='<div class="empty">Загружаю платежи за '+escapeHtml(monthLabel(selected))+'…</div>';
  var data=await api('/api/mandatory-payments?month='+encodeURIComponent(selected),{method:'GET',headers:{}});
  renderPayments(data.payments||[]);
}

function filteredOperations(){
  var query=String(state.operationQuery||'').trim().toLocaleLowerCase('ru-RU');
  var type=state.operationType||'all';
  return state.operations.filter(function(o){
    if(type!=='all'&&o.operation_type!==type)return false;
    if(!query)return true;
    return [o.description,o.category_name,o.debt_name,o.operation_date,o.operation_type==='income'?'доход':'расход'].join(' ').toLocaleLowerCase('ru-RU').indexOf(query)!==-1;
  });
}
function renderOperations(operations){
  state.operations=Array.isArray(operations)?operations:[];
  var filtered=filteredOperations();
  $('operationSearchCount').textContent=filtered.length+' из '+state.operations.length;
  if(!filtered.length){$('operationTable').innerHTML='<tr><td colspan="6" class="empty">По этому запросу ничего не найдено.</td></tr>';return;}
  $('operationTable').innerHTML=filtered.map(function(o){
    var isIncome=o.operation_type==='income';
    var type=isIncome?'Доход':'Расход';
    var operationDate=String(o.operation_date||'');
    var dateParts=operationDate.split('-');
    var dateText=dateParts.length===3?dateParts[2]+'.'+dateParts[1]+'.'+dateParts[0]:operationDate;
    var name=o.description||o.debt_name||type;
    var group=o.category_name||o.debt_name||'—';
    var isPetFood=!isIncome&&o.category_name==='Питомцы'&&/корм|грандорф|grandorf|jarvi|джарви/i.test(name);
    var stockButton=isPetFood?'<button class="button" type="button" data-stock-id="'+Number(o.id)+'" data-stock-months="'+Number(o.stock_months||0)+'">'+(o.stock_months?'Запас: '+Number(o.stock_months)+' мес.':'Отметить запас')+'</button>':'';
    var canEdit=!isIncome&&!o.debt_id&&['Кредитка Озон','Кредитная карта','Кредит на машину','Ипотека','Коммунальные услуги'].indexOf(String(o.description||''))===-1;
    var editButton=canEdit?'<button class="button operation-edit-trigger" type="button" data-edit-operation="'+Number(o.id)+'" data-edit-amount="'+Number(o.amount||0)+'" data-edit-date="'+escapeHtml(operationDate)+'" data-edit-category="'+escapeHtml(o.category_name||'')+'" data-edit-description="'+escapeHtml(o.description||'')+'">Изменить</button>':'';
    var cancelButton='<button class="button operation-cancel" type="button" data-cancel-operation="'+Number(o.id)+'" data-cancel-kind="'+(isIncome?'income':'expense')+'" data-cancel-title="'+escapeHtml(name)+'" data-cancel-amount="'+Number(o.amount||0)+'">Отменить</button>';
    return '<tr><td>'+escapeHtml(dateText)+'</td><td><span class="type">'+type+'</span></td><td>'+escapeHtml(name)+(stockButton?'<div style="margin-top:8px">'+stockButton+'</div>':'')+'</td><td>'+escapeHtml(group)+'</td><td class="right '+(isIncome?'positive':'negative')+'">'+(isIncome?'+':'−')+money(o.amount)+'</td><td>'+editButton+cancelButton+'</td></tr>';
  }).join('');
  Array.prototype.forEach.call($('operationTable').querySelectorAll('[data-cancel-operation]'),function(button){
    button.addEventListener('click',async function(){
      var kind=button.getAttribute('data-cancel-kind')==='income'?'доход':'расход';
      var title=button.getAttribute('data-cancel-title')||kind;
      var amount=Number(button.getAttribute('data-cancel-amount')||0);
      if(!window.confirm('Отменить '+kind+' «'+title+'» на сумму '+money(amount)+'? Запись исчезнет из истории, а связанные распределения или платёж будут скорректированы.'))return;
      try{
        setBusy(true);
        var cancellation=await api('/api/operation/cancel',{method:'POST',body:JSON.stringify({operation_id:Number(button.getAttribute('data-cancel-operation'))})});
        await reload();
        showToast(cancellation.warning||'Операция отменена.');
      }catch(error){showToast(error.message);}
      finally{setBusy(false);}
    });
  });
  Array.prototype.forEach.call($('operationTable').querySelectorAll('[data-stock-id]'),function(button){
    button.addEventListener('click',async function(){
      var raw=window.prompt('На сколько месяцев хватит этого корма? Введи число от 1 до 24.',button.getAttribute('data-stock-months')||'3');
      if(raw===null)return;
      var months=Number(raw);
      if(!Number.isInteger(months)||months<1||months>24){showToast('Укажи срок от 1 до 24 месяцев.');return;}
      try{setBusy(true);await api('/api/stock',{method:'POST',body:JSON.stringify({operation_id:Number(button.getAttribute('data-stock-id')),months:months})});await reload();showToast('Срок запаса записан.');}
      catch(error){showToast(error.message);}
      finally{setBusy(false);}
    });
  });
}
function renderAdjustments(items){
  if(!items.length){$('adjustmentTable').innerHTML='<tr><td colspan="5" class="empty">Реальный остаток ещё не корректировали.</td></tr>';return;}
  $('adjustmentTable').innerHTML=items.map(function(a){
    return '<tr><td>'+escapeHtml(a.created_at)+'</td><td>'+escapeHtml(a.note||'Корректировка')+'</td><td>'+money(a.previous_balance)+'</td><td>'+money(a.target_balance)+'</td><td class="right '+(Number(a.delta)>=0?'positive':'negative')+'">'+(Number(a.delta)>=0?'+':'−')+money(Math.abs(Number(a.delta)))+'</td></tr>';
  }).join('');
}
function moscowToday(){
  return new Date(Date.now()+3*60*60*1000).toISOString().slice(0,10);
}
async function reload(month){
  var selected=month||$('monthPicker').value;
  var path='/api/dashboard';
  if(selected)path+='?month='+encodeURIComponent(selected);
  var data=await api(path,{method:'GET',headers:{}});
  render(data);
}
function shiftMonth(month, delta){
  var parts=String(month||'').split('-');
  var year=Number(parts[0]), number=Number(parts[1]);
  if(!year||!number)return '';
  var value=new Date(Date.UTC(year,number-1+delta,1));
  return value.getUTCFullYear()+'-'+String(value.getUTCMonth()+1).padStart(2,'0');
}
function monthLabel(month){
  var parts=String(month||'').split('-');
  var names=['январь','февраль','март','апрель','май','июнь','июль','август','сентябрь','октябрь','ноябрь','декабрь'];
  var index=Number(parts[1])-1;
  return index>=0&&index<12?names[index]+' '+parts[0]:month;
}
function initMonthEndNotice(){
  var today=moscowToday();
  var parts=today.split('-');
  var next=shiftMonth(today.slice(0,7),1);
  var lastDay=new Date(Date.UTC(Number(parts[0]),Number(parts[1]),0)).getUTCDate();
  if(Number(parts[2])===lastDay){
    $('monthEndNotice').classList.add('show');
    $('monthEndNoticeMonth').textContent=monthLabel(next);
  }
}
function updateLimitTotal(){
  var inputs=$('limitRows').querySelectorAll('[data-limit-input]');
  var total=0;
  Array.prototype.forEach.call(inputs,function(input){
    var amount=Number(input.value);
    if(Number.isFinite(amount)&&amount>=0)total+=amount;
  });
  $('limitTotal').textContent=money(total);
}
function renderLimitEditor(data){
  state.limits=data;
  var readOnly=data.month<moscowToday().slice(0,7);
  $('limitPreviousNote').textContent='Кнопка «Как в прошлом месяце» подставляет лимит за '+monthLabel(data.previous_month)+'.';
  $('limitRows').innerHTML=(data.categories||[]).map(function(category){
    var id=Number(category.id);
    var previous=Number(category.previous_limit||0);
    return '<div class="limit-row">'+
      '<div><div class="limit-row-name">'+escapeHtml(category.name)+'</div>'+
      '<div class="limit-row-previous">В прошлом месяце: '+money(previous)+'</div></div>'+
      '<div class="form-field"><label for="limitInput'+id+'">Лимит, ₽</label>'+
      '<input id="limitInput'+id+'" type="number" min="0" step="0.01" required data-limit-input="'+id+'" value="'+Number(category.monthly_limit||0)+'" '+(readOnly?'disabled':'')+'></div>'+
      '<button class="button" type="button" data-copy-limit="'+id+'" data-previous-limit="'+previous+'" '+(readOnly?'disabled':'')+'>Как в прошлом месяце</button>'+
      '</div>';
  }).join('')||'<div class="empty">Активные категории не найдены.</div>';
  Array.prototype.forEach.call($('limitRows').querySelectorAll('[data-limit-input]'),function(input){
    input.addEventListener('input',updateLimitTotal);
  });
  Array.prototype.forEach.call($('limitRows').querySelectorAll('[data-copy-limit]'),function(button){
    button.addEventListener('click',function(){
      var input=$('limitInput'+button.getAttribute('data-copy-limit'));
      if(!input)return;
      input.value=button.getAttribute('data-previous-limit')||'0';
      updateLimitTotal();
    });
  });
  updateLimitTotal();
  $('saveLimitsButton').disabled=readOnly;
  $('limitStatus').textContent=readOnly?'Прошлые месяцы доступны только для просмотра.':'';
}
async function loadLimitEditor(month){
  var selected=month||$('monthPicker').value||moscowToday().slice(0,7);
  if(!/^\d{4}-(0[1-9]|1[0-2])$/.test(selected)){
    $('limitStatus').textContent='Выбери корректный месяц.';
    return;
  }
  var requestId=++state.limitRequestId;
  $('limitRows').innerHTML='<div class="empty">Загружаю лимиты…</div>';
  $('limitStatus').textContent='';
  try{
    var data=await api('/api/category-limits?month='+encodeURIComponent(selected),{method:'GET',headers:{}});
    if(requestId!==state.limitRequestId)return;
    renderLimitEditor(data);
  }catch(error){
    if(requestId!==state.limitRequestId)return;
    $('limitRows').innerHTML='<div class="empty">Не удалось загрузить лимиты. Попробуй ещё раз.</div>';
    $('limitStatus').textContent=error.message;
  }
}
async function saveCategoryLimits(){
  if(state.busy)return;
  var month=$('monthPicker').value;
  if(month<moscowToday().slice(0,7)){
    $('limitStatus').textContent='Прошлые месяцы доступны только для просмотра.';
    return;
  }
  var inputs=$('limitRows').querySelectorAll('[data-limit-input]');
  var categories=[];
  var invalid=false;
  Array.prototype.forEach.call(inputs,function(input){
    var value=String(input.value||'').trim();
    var amount=Number(value);
    if(value===''||!Number.isFinite(amount)||amount<0){
      input.setCustomValidity('Укажи сумму не меньше нуля.');
      input.reportValidity();
      invalid=true;
      return;
    }
    input.setCustomValidity('');
    categories.push({category_id:Number(input.getAttribute('data-limit-input')),monthly_limit:amount});
  });
  if(invalid)return;
  if(!categories.length){
    $('limitStatus').textContent='Нет категорий для сохранения.';
    return;
  }
  var button=$('saveLimitsButton');
  button.disabled=true;
  $('limitStatus').textContent='Сохраняю…';
  try{
    var result=await api('/api/category-limits',{method:'POST',body:JSON.stringify({month:month,categories:categories})});
    $('limitStatus').textContent='Сохранено на '+monthLabel(month)+'. Всего: '+money(result.total)+'.';
    showToast('Лимиты на '+monthLabel(month)+' сохранены.');
    await loadLimitEditor(month);
  }catch(error){
    $('limitStatus').textContent=error.message;
    showToast(error.message);
  }finally{
    button.disabled=false;
  }
}
async function createCategory(event){
  event.preventDefault();
  if(state.busy)return;
  var name=$('newCategoryName').value.trim();
  var amount=Number($('newCategoryLimit').value);
  var month=$('monthPicker').value;
  if(!name){showToast('Укажи название категории.');return;}
  if(!Number.isFinite(amount)||amount<=0){showToast('Лимит новой категории должен быть больше нуля.');return;}
  var button=$('createCategoryButton');
  button.disabled=true;
  try{
    var result=await api('/api/categories',{method:'POST',body:JSON.stringify({name:name,month:month,monthly_limit:amount})});
    $('categoryCreateForm').reset();
    await reload(month);
    await loadLimitEditor(month);
    showToast('Категория «'+result.category.name+'» добавлена.');
  }catch(error){showToast(error.message);}
  finally{button.disabled=false;}
}
function applyQuickUpdate(update){
  if(!update||!update.report||!state.data)return false;
  if(String(update.month)!==String(state.month))return false;

  state.data.report=update.report;
  if(update.operation){
    var operations=Array.isArray(state.data.operations)?state.data.operations.slice():[];
    operations=operations.filter(function(item){
      return Number(item.id)!==Number(update.operation.id);
    });
    operations.push(update.operation);
    operations.sort(function(a,b){
      var dateA=String(a.operation_date||'');
      var dateB=String(b.operation_date||'');
      if(dateA!==dateB)return dateB.localeCompare(dateA);
      return Number(b.id||0)-Number(a.id||0);
    });
    state.data.operations=operations.slice(0,500);
  }
  render(state.data);
  return true;
}
async function refreshAfterOperation(month, operationId){
  var version=++state.refreshVersion;
  var path='/api/quick-dashboard?month='+encodeURIComponent(month||state.month);
  if(operationId)path+='&operation_id='+encodeURIComponent(operationId);
  try{
    var update=await api(path,{method:'GET',headers:{}});
    if(version!==state.refreshVersion)return;
    if(String(state.month)!==String(update.month))return;
    if(!applyQuickUpdate(update)){
      showToast('Запись сохранена. Обнови страницу, чтобы увидеть новые суммы.');
    }
  }catch(error){
    if(version===state.refreshVersion){
      showToast('Запись сохранена, но обновить суммы не удалось. Не записывай её повторно.');
    }
  }
}
async function submitForm(form, path, buildBody, successMessage, onSuccess){
  if(state.busy)return;
  try{
    setBusy(true);
    var refreshMonth=state.month;
    var body=buildBody();
    var result=await api(path,{method:'POST',body:JSON.stringify(body)});
    form.reset();
    if(form.id==='expenseForm')$('expenseDate').value=moscowToday();
    if(form.id==='incomeForm')$('incomeDate').value=moscowToday();
    if(onSuccess)onSuccess(result);
    var warning=result&&(result.allocation_warning||(result.result&&result.result.allocation_warning));
    showToast(warning?successMessage+' '+warning:successMessage);

    if(path==='/api/expense'||path==='/api/income'){
      var savedOperationId=result&&result.result?result.result.operation_id:null;
      refreshAfterOperation(refreshMonth,savedOperationId);
    }else{
      try{await reload();}catch(refreshError){showToast(successMessage+' Обнови страницу, чтобы проверить новый остаток.');}
    }
  }
  catch(error){showToast(error.message);}
  finally{setBusy(false);}
}
$('loginForm').addEventListener('submit',async function(event){
  event.preventDefault();$('loginError').textContent='';
  try{
    var response=await fetch('/api/login',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({password:$('passwordInput').value})});
    var data={};try{data=await response.json();}catch(e){}
    if(!response.ok){$('loginError').textContent=data.error||'Не удалось войти.';return;}
    $('loginOverlay').classList.remove('show');$('passwordInput').value='';$('loginForm').style.display='grid';$('loginMessage').textContent='Введи пароль веб-приложения, чтобы открыть семейный бюджет.';
    showView('home');await reload();showToast('Вход выполнен.');
  }catch(e){$('loginError').textContent='Не удалось подключиться. Попробуй ещё раз.';}
});
// Обработчик вызывается напрямую из кнопки.
$('logoutButton').addEventListener('click',async function(){try{await api('/api/logout',{method:'POST',body:'{}'});}catch(e){}showLogin();});

Array.prototype.forEach.call(document.querySelectorAll('[data-view-target]'),function(button){
  button.addEventListener('click',function(event){
    event.preventDefault();
    showView(button.getAttribute('data-view-target'));
  });
});
$('operationSearchInput').addEventListener('input',function(){state.operationQuery=this.value;renderOperations(state.operations);});
$('exportOperationsButton').addEventListener('click',function(){
  var rows=filteredOperations();
  if(!rows.length){showToast('Нет операций для экспорта.');return;}
  var csvRows=[['Дата','Тип','Описание','Категория / долг','Сумма']];
  rows.forEach(function(o){csvRows.push([o.operation_date||'',o.operation_type==='income'?'Доход':'Расход',o.description||o.debt_name||'',o.category_name||o.debt_name||'',Number(o.amount||0).toFixed(2).replace('.',',')]);});
  var csv='\uFEFF'+csvRows.map(function(row){return row.map(function(value){return '"'+String(value==null?'':value).replace(/"/g,'""')+'"';}).join(';');}).join('\r\n');
  var blob=new Blob([csv],{type:'text/csv;charset=utf-8;'});
  var url=URL.createObjectURL(blob),link=document.createElement('a');
  link.href=url;link.download='семейный-бюджет-'+(state.month||'операции')+'.csv';
  document.body.appendChild(link);link.click();link.remove();URL.revokeObjectURL(url);
  showToast('Файл с операциями подготовлен для Excel.');
});
$('operationTable').addEventListener('click',function(event){
  var button=event.target.closest('[data-edit-operation]');
  if(!button)return;
  $('editOperationId').value=button.getAttribute('data-edit-operation');
  $('editOperationAmount').value=button.getAttribute('data-edit-amount');
  $('editOperationDate').value=button.getAttribute('data-edit-date');
  $('editOperationDescription').value=button.getAttribute('data-edit-description')||'';
  var category=$('editOperationCategory');
  category.innerHTML=$('expenseCategory').innerHTML;
  category.value=button.getAttribute('data-edit-category')||'';
  $('operationEditError').textContent='';
  $('operationEditOverlay').classList.add('show');
  $('operationEditOverlay').setAttribute('aria-hidden','false');
});
function closeOperationEdit(){
  $('operationEditOverlay').classList.remove('show');
  $('operationEditOverlay').setAttribute('aria-hidden','true');
}
$('closeOperationEditButton').addEventListener('click',closeOperationEdit);
$('operationEditForm').addEventListener('submit',async function(event){
  event.preventDefault();
  var button=this.querySelector('button[type="submit"]');
  button.disabled=true;$('operationEditError').textContent='';
  try{
    await api('/api/operation/update',{method:'POST',body:JSON.stringify({
      operation_id:Number($('editOperationId').value),
      amount:$('editOperationAmount').value,
      operation_date:$('editOperationDate').value,
      category:$('editOperationCategory').value,
      description:$('editOperationDescription').value
    })});
    closeOperationEdit();await reload();
    showToast('Изменения операции сохранены.');
  }catch(error){$('operationEditError').textContent=error.message;}
  finally{button.disabled=false;}
});
$('operationTypeFilter').addEventListener('change',function(){state.operationType=this.value;renderOperations(state.operations);});
$('monthPicker').addEventListener('change',async function(){var month=$('monthPicker').value;try{setBusy(true);await reload(month);await loadLimitEditor(month);}catch(error){showToast(error.message);}finally{setBusy(false);}});
$('creditMonthPicker').value=moscowToday().slice(0,7);
$('creditMonthPicker').addEventListener('change',function(){loadCreditPayments($('creditMonthPicker').value).catch(function(error){showToast(error.message);});});
$('saveLimitsButton').addEventListener('click',saveCategoryLimits);
$('categoryCreateForm').addEventListener('submit',createCategory);
$('monthEndSetLimitsButton').addEventListener('click',async function(){var next=shiftMonth(moscowToday().slice(0,7),1);$('monthPicker').value=next;try{await reload(next);showView('categories');}catch(error){showToast(error.message);}});
$('categoryDetailClose').addEventListener('click',function(){renderCategoryDetail('');window.scrollTo({top:0,behavior:'smooth'});});
$('expenseForm').addEventListener('submit',function(event){event.preventDefault();submitForm(event.currentTarget,'/api/expense',function(){return {amount:$('expenseAmount').value,category:$('expenseCategory').value,operation_date:$('expenseDate').value};},'Расход записан.');});
$('incomeForm').addEventListener('submit',function(event){event.preventDefault();submitForm(event.currentTarget,'/api/income',function(){return {amount:$('incomeAmount').value,description:$('incomeDescription').value,operation_date:$('incomeDate').value};},'Доход записан.');});
var pendingSavingsRequestId='';
$('savingsForm').addEventListener('submit',function(event){
  event.preventDefault();
  if(!pendingSavingsRequestId)pendingSavingsRequestId=window.crypto&&window.crypto.randomUUID?window.crypto.randomUUID():('req_'+Date.now()+'_'+Math.random().toString(36).slice(2));
  submitForm(event.currentTarget,'/api/savings',function(){return {amount:$('savingsInput').value,request_id:pendingSavingsRequestId};},'Пополнение копилки подтверждено.',function(){pendingSavingsRequestId='';});
});
$('resetSavingsButton').addEventListener('click',function(){
  var current=Number(($('savingsAmountLarge').textContent||'').replace(/[^0-9,.-]/g,'').replace(',','.'))||0;
  if(!window.confirm('Обнулить копилку? Текущий остаток '+money(current)+' вернётся в реальные деньги. История пополнений сохранится.'))return;
  var button=this;
  button.disabled=true;
  fetch('/api/savings/reset',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})
    .then(function(response){return response.json().then(function(data){if(!response.ok)throw new Error(data.error||'Не удалось обнулить копилку.');return data;});})
    .then(function(){showToast('Копилка обнулена.');reload();})
    .catch(function(error){showToast(error.message||'Не удалось обнулить копилку.');})
    .finally(function(){button.disabled=false;});
});
$('balanceEditButton').addEventListener('click',function(){
  var panel=$('balanceEditPanel');
  var willOpen=!panel.classList.contains('show');
  panel.classList.toggle('show',willOpen);
  this.setAttribute('aria-expanded',willOpen?'true':'false');
  if(willOpen)$('balanceInput').focus();
});
$('balanceForm').addEventListener('submit',function(event){event.preventDefault();var target=Number($('balanceInput').value);if(!Number.isFinite(target)||target<0){showToast('Введи реальный остаток не меньше нуля.');return;}if(!window.confirm('Установить реальный остаток '+money(target)+'? История доходов и расходов не изменится.'))return;submitForm(event.currentTarget,'/api/balance',function(){return {amount:target};},'Реальный остаток обновлён.');});
(function initOperationDates(){
  var today=moscowToday();
  $('expenseDate').value=today;
  $('incomeDate').value=today;
})();
initMonthEndNotice();
initCreditForms();
(async function init(){
  try{
    await reload();
    await loadCreditPayments($('creditMonthPicker').value);
  }catch(error){if(error.message!=='Нужно войти заново.')showToast(error.message);}
})();
})();
</script>
</body>
</html>
'''