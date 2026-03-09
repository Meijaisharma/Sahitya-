import os, asyncio
from telethon import TelegramClient
from aiohttp import web
import aiohttp_cors

API_ID = 34092408
API_HASH = "13bdb62f6a9424169574109474cd6bde"
SESSION_NAME = "PathshalaSession"
CHANNEL_USERNAME = "pathshalax"

client = TelegramClient(SESSION_NAME, API_ID, API_HASH, connection_retries=5, retry_delay=1)
routes = web.RouteTableDef()
thumb_cache = {}

def get_real_id(class_id):
    cid = int(class_id)
    if 1 <= cid <= 115: return cid + 1
    elif cid >= 116: return cid + 43
    return cid

HOME_HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>हिंदी साहित्य - PathshalaX</title><script src="https://cdn.tailwindcss.com"></script><style>body { font-family: -apple-system, sans-serif; background-color: #f2f2f7; color: #000; } .glass-nav { background: rgba(255, 255, 255, 0.85); backdrop-filter: blur(12px); border-bottom: 1px solid rgba(0,0,0,0.05); } .card { background: #fff; border-radius: 24px; box-shadow: 0 10px 30px rgba(0,0,0,0.03); transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1); padding: 12px; } .card:active { transform: scale(0.95); } .bottom-bar { background: rgba(0,0,0,0.85); backdrop-filter: blur(15px); border-radius: 40px; padding: 12px 24px; display: flex; gap: 30px; align-items: center; justify-content: center; box-shadow: 0 15px 40px rgba(0,0,0,0.3); transition: all 0.3s ease; } .hide-scroll::-webkit-scrollbar { display: none; } .hide-scroll { -ms-overflow-style: none; scrollbar-width: none; }</style></head><body class="pb-32">
<div id="searchOverlay" class="fixed inset-0 bg-black/60 backdrop-blur-md z-[100] hidden flex-col items-center pt-20 px-4 opacity-0 transition-all duration-300 ease-out"><div class="w-full max-w-md flex justify-end mb-4"><svg onclick="closeSearch()" viewBox="0 0 24 24" width="32" height="32" fill="white" class="cursor-pointer active:scale-75 transition-transform"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></div><div class="w-full max-w-md bg-white rounded-full flex items-center px-5 py-3.5 shadow-2xl transform translate-y-4 transition-transform duration-300" id="searchBox"><svg viewBox="0 0 24 24" width="22" height="22" fill="#666"><path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg><input type="text" id="searchInput" placeholder="Search Lecture number..." class="flex-1 outline-none border-none bg-transparent px-3 text-gray-900 font-bold text-lg" oninput="renderCards()"></div></div>
<nav class="glass-nav fixed top-0 w-full z-40 px-6 pt-10 pb-4 flex justify-between items-center shadow-sm transition-all"><h1 class="text-3xl font-black tracking-tight text-gray-900">हिंदी साहित्य</h1><div class="w-10 h-10 rounded-full bg-white shadow flex items-center justify-center cursor-pointer active:scale-90 transition-transform" onclick="openSearch()"><svg viewBox="0 0 24 24" width="20" height="20"><path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg></div></nav>
<div class="grid grid-cols-2 gap-4 px-6 mt-32" id="cardContainer"></div>
<div class="text-center mt-12 mb-8 text-gray-400 text-[10px] font-black tracking-widest uppercase">Crafted with ♥️ By Jai Sharma</div>
<div class="fixed bottom-6 left-1/2 transform -translate-x-1/2 bottom-bar z-50"><svg id="navHome" onclick="setView('all')" viewBox="0 0 24 24" width="26" height="26" fill="white" class="cursor-pointer transition-all duration-200 active:scale-75"><path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/></svg><svg id="navSearch" onclick="openSearch()" viewBox="0 0 24 24" width="24" height="24" fill="white" class="cursor-pointer opacity-50 hover:opacity-100 transition-all duration-200 active:scale-75"><path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg><svg id="navLike" onclick="setView('liked')" viewBox="0 0 24 24" width="24" height="24" fill="white" class="cursor-pointer opacity-50 transition-all duration-200 active:scale-75"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg></div>
<script>
    let likedClasses = JSON.parse(localStorage.getItem('likedClasses') || '[]'); let currentView = 'all';
    function renderCards() {
        const container = document.getElementById('cardContainer'); const query = document.getElementById('searchInput').value.trim().toLowerCase(); container.innerHTML = ''; let found = false;
        for (let i = 1; i <= 157; i++) {
            if (currentView === 'liked' && !likedClasses.includes(i)) continue;
            if (query && !i.toString().includes(query)) continue;
            found = true; let isLiked = likedClasses.includes(i); let heartFill = isLiked ? '#ef4444' : 'none'; let heartStroke = isLiked ? '#ef4444' : '#fff'; let heartClass = isLiked ? 'text-red-500 scale-110' : 'text-gray-100 hover:scale-110';
            container.innerHTML += `<div class="card cursor-pointer flex flex-col gap-2"><div class="w-full h-36 rounded-xl bg-gray-200 relative overflow-hidden" onclick="window.location.href='/player?id=${i}'"><img src="/thumb/${i}" loading="lazy" class="w-full h-full object-cover transition-opacity duration-500" onload="this.style.opacity=1" style="opacity:0" onerror="this.src='https://via.placeholder.com/300x200.png?text=Class+${i}';this.style.opacity=1;" /><div class="absolute top-2 right-2 bg-black/30 backdrop-blur-md rounded-full p-2 shadow-sm transition-all duration-300 active:scale-75 ${heartClass}" onclick="toggleLike(event, ${i})"><svg viewBox="0 0 24 24" width="16" height="16" fill="${heartFill}" stroke="${heartStroke}" stroke-width="2"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg></div><div class="absolute bottom-2 left-2 bg-black/60 backdrop-blur text-white p-1 rounded-full"><svg viewBox="0 0 24 24" width="14" height="14" fill="white"><path d="M8 5v14l11-7z"/></svg></div></div><div class="px-1" onclick="window.location.href='/player?id=${i}'"><p class="text-[10px] text-gray-500 font-bold mb-0.5 tracking-wide">LECTURE #${i}</p><h3 class="text-[13px] font-bold text-gray-900 leading-tight">हिंदी साहित्य (कक्षा ${i})</h3></div></div>`;
        }
        if (!found) container.innerHTML = `<div class="col-span-2 text-center text-gray-500 py-10 font-medium">No classes found.</div>`;
    }
    function toggleLike(e, id) { e.stopPropagation(); if (likedClasses.includes(id)) { likedClasses = likedClasses.filter(v => v !== id); } else { likedClasses.push(id); } localStorage.setItem('likedClasses', JSON.stringify(likedClasses)); renderCards(); }
    function setView(view) { currentView = view; document.getElementById('navHome').classList.toggle('opacity-50', view !== 'all'); document.getElementById('navHome').classList.toggle('scale-110', view === 'all'); document.getElementById('navLike').classList.toggle('opacity-50', view !== 'liked'); document.getElementById('navLike').classList.toggle('scale-110', view === 'liked'); renderCards(); }
    function openSearch() { const overlay = document.getElementById('searchOverlay'); const box = document.getElementById('searchBox'); overlay.classList.remove('hidden'); setTimeout(() => { overlay.classList.remove('opacity-0'); box.classList.remove('translate-y-4'); document.getElementById('searchInput').focus(); }, 10); }
    function closeSearch() { const overlay = document.getElementById('searchOverlay'); const box = document.getElementById('searchBox'); overlay.classList.add('opacity-0'); box.classList.add('translate-y-4'); setTimeout(() => { overlay.classList.add('hidden'); document.getElementById('searchInput').value=''; renderCards(); }, 300); }
    window.onload = renderCards;
</script></body></html>"""
STANDARD_PLAYER_HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Class __ID__</title><script src="https://cdn.tailwindcss.com"></script><link rel="stylesheet" href="https://cdn.plyr.io/3.7.8/plyr.css" /><style>body { background-color: #f8f9fa; font-family: -apple-system, sans-serif; } .glass-card { background: white; border-radius: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.05); border: 1px solid rgba(0,0,0,0.02); } .cinema-btn { position: absolute; bottom: 8px; right: 8px; z-index: 999; background: rgba(0,0,0,0.6); backdrop-filter: blur(4px); border: 1px solid rgba(255,255,255,0.15); padding: 5px 8px; border-radius: 6px; color: white; font-weight: bold; font-size: 10px; display: flex; align-items: center; gap: 4px; cursor: pointer; transition: transform 0.2s; letter-spacing: 0.5px;} .cinema-btn:active { transform: scale(0.9); } .plyr__controls[data-plyr="fullscreen"] { display: none !important; } </style></head><body class="pb-10"><div style="position:relative; width:100%; background:#000;" class="sticky top-0 z-50 shadow-xl"><video id="player" playsinline controls><source src="/stream/__ID__" type="video/mp4" /></video><div class="cinema-btn" onclick="goToCinema()"><svg viewBox="0 0 24 24" width="12" height="12" fill="white"><path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/></svg> CINEMA</div></div><div class="max-w-4xl mx-auto px-4 py-6"><div class="flex items-center gap-4 mb-6"><div class="w-10 h-10 bg-white shadow border border-gray-100 rounded-full flex items-center justify-center cursor-pointer active:scale-90 transition" onclick="window.location.href='/'"><svg viewBox="0 0 24 24" width="20" height="20"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/></svg></div><h1 class="text-2xl font-black text-gray-900">Lecture __ID__</h1></div><div class="glass-card p-5 text-[13px] text-gray-700 font-medium whitespace-pre-wrap leading-relaxed">__CAPTION__</div></div><div class="text-center py-6 text-gray-400 text-[10px] font-black tracking-widest uppercase">Crafted with ♥️ By Jai Sharma</div><script src="https://cdn.plyr.io/3.7.8/plyr.js"></script><script>const player = new Plyr('#player', { controls:['play-large', 'play', 'progress', 'current-time', 'mute', 'volume', 'settings'], speed: { selected: 1, options:[0.5, 1, 1.25, 1.5, 2] } }); function goToCinema() { window.location.href = '/cinema?id=__ID__&t=' + (player.currentTime || 0); }</script></body></html>"""
CINEMA_HTML_PART1 = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no"><title>__TITLE__</title><link href="https://fonts.googleapis.com/css2?family=Rozha+One&display=swap" rel="stylesheet"><style>
body,html{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;font-family:-apple-system,sans-serif;user-select:none;-webkit-user-select:none;}
.video-container{position:relative;width:100%;height:100vh;display:flex;justify-content:center;align-items:center;background:#000; touch-action:none;} 
video{width:100%;height:100%;object-fit:contain; transition: object-fit 0.3s;} .video-fill { object-fit: cover !important; }
#brightnessOverlay { position:absolute; inset:0; background:black; opacity:0; pointer-events:none; z-index:5; }
.loader-overlay{position:absolute;inset:0;display:flex;justify-content:center;align-items:center;background:rgba(0,0,0,0.8);z-index:50; transition:opacity 0.3s ease; pointer-events:none;}
.morph-loader { width: 55px; height: 55px; background: #4285F4; animation: morph 2.5s ease-in-out infinite alternate; }
@keyframes morph { 0% { border-radius: 50%; transform: rotate(0deg) scale(1); background-color: #4285F4; } 25% { border-radius: 30% 70% 70% 30% / 30% 30% 70% 70%; transform: rotate(90deg) scale(1.1); background-color: #DB4437; } 50% { border-radius: 15px; transform: rotate(180deg) scale(1); background-color: #F4B400; } 75% { border-radius: 40% 60% 60% 40% / 60% 40% 60% 40%; transform: rotate(270deg) scale(1.1); background-color: #0F9D58; } 100% { border-radius: 50%; transform: rotate(360deg) scale(1); background-color: #4285F4; } }

/* Double Tap & Swipe Gestures */
.tap-zone { position:absolute; top:0; bottom:15%; width:35%; z-index:10; } .tap-left { left:0; } .tap-right { right:0; }
.ripple-fx { position:absolute; width:150px; height:150px; background:rgba(255,255,255,0.25); border-radius:50%; transform:translate(-50%, -50%) scale(0); animation:rippleAnim 0.5s cubic-bezier(0.4, 0, 0.2, 1) forwards; pointer-events:none; z-index:15; }
@keyframes rippleAnim { to { transform:translate(-50%, -50%) scale(4); opacity:0; } }
.skip-indicator { position:absolute; top:40%; background:rgba(0,0,0,0.7); backdrop-filter:blur(10px); color:white; padding:12px 24px; border-radius:30px; font-weight:bold; font-size:16px; opacity:0; pointer-events:none; transition:opacity 0.2s; display:flex; align-items:center; gap:8px; z-index:25; transform: translateY(-50%);}
.skip-left { left:15%; } .skip-right { right:15%; }

/* Ultra Smooth Controls */
.controls-overlay { position:absolute; inset:0; display:flex; flex-direction:column; justify-content:space-between; background:linear-gradient(to bottom, rgba(0,0,0,0.85) 0%, transparent 20%, transparent 80%, rgba(0,0,0,0.85) 100%); transition:opacity 0.2s ease-in-out; z-index:20; padding:20px 30px; pointer-events:none; } 
.controls-overlay.active { opacity:1; pointer-events:auto; } .controls-overlay:not(.active) { opacity:0; }
.top-bar, .bottom-controls { display:flex; justify-content:space-between; align-items:center; width:100%; color:white; } .top-left { display:flex; align-items:center; gap:15px; cursor:pointer; } .top-right { display:flex; gap:20px; } 

/* Center Action Buttons */
.center-actions { position:absolute; top:50%; left:50%; transform:translate(-50%, -50%); display:flex; align-items:center; gap:50px; justify-content:center; pointer-events:auto; }
.center-btn { background:rgba(0,0,0,0.5); backdrop-filter:blur(5px); border-radius:50%; padding:15px; cursor:pointer; display:flex; justify-content:center; align-items:center; transition:transform 0.1s, background 0.2s; }
.center-btn:active { transform:scale(0.85); background:rgba(255,255,255,0.2); }

.progress-container { display:flex; align-items:center; gap:15px; width:100%; color:white; font-size:13px; font-weight:bold; margin-bottom:15px;} input[type=range] { -webkit-appearance:none; width:100%; background:transparent; height:4px; border-radius:2px; cursor:pointer; } input[type=range]::-webkit-slider-runnable-track { width:100%; height:4px; background:rgba(255,255,255,0.3); border-radius:2px; } input[type=range]::-webkit-slider-thumb { -webkit-appearance:none; height:16px; width:16px; border-radius:50%; background:#eab308; margin-top:-6px; box-shadow:0 0 10px rgba(0,0,0,0.8); transition:transform 0.1s;} input[type=range]::-webkit-slider-thumb:active { transform:scale(1.3); } 
svg { fill:currentColor; cursor:pointer; } .icon-btn { background:none; border:none; color:white; cursor:pointer; display:flex; align-items:center; justify-content:center; transition:transform 0.2s; } .icon-btn:active { transform: scale(0.8); }
.settings-overlay { position:absolute; inset:0; background:rgba(0,0,0,0.8); z-index:50; display:none; align-items:center; justify-content:center; backdrop-filter:blur(5px); } .settings-overlay.active { display:flex; pointer-events:auto;} .info-modal-box { background:linear-gradient(145deg, #18181b, #27272a); border-radius:16px; width:450px; max-width:90%; max-height:80vh; overflow-y:auto; box-shadow:0 20px 50px rgba(0,0,0,0.9); border:1px solid #3f3f46; position:relative; padding:30px 25px; } .info-modal-close { position:absolute; top:15px; right:15px; background:rgba(255,255,255,0.1); border-radius:50%; padding:5px; cursor:pointer; } .rozha-text { font-family:'Rozha One',serif; font-size:18px; line-height:1.8; color:#f4f4f5; text-align:center; } .rozha-title { font-family:'Rozha One',serif; font-size:26px; color:#eab308; text-align:center; margin-bottom:20px; border-bottom:1px solid #52525b; padding-bottom:10px; } .settings-modal { background:#222; border-radius:12px; width:320px; color:white; overflow:hidden; } .menu-item { padding:15px 20px; cursor:pointer; display:flex; justify-content:space-between; font-size:14px; border-bottom:1px solid #333; } .menu-item.active-speed { color:#eab308; }
.gesture-ui { position:absolute; top:50%; transform:translateY(-50%); background:rgba(0,0,0,0.6); backdrop-filter:blur(10px); padding:15px 10px; border-radius:20px; display:flex; flex-direction:column; align-items:center; gap:10px; opacity:0; transition:opacity 0.2s; z-index:30; pointer-events:none; } .gesture-ui svg { width:24px; height:24px; fill:white; } .gesture-bar-bg { width:4px; height:100px; background:rgba(255,255,255,0.2); border-radius:2px; position:relative; overflow:hidden; } .gesture-bar-fill { position:absolute; bottom:0; width:100%; background:#eab308; border-radius:2px; transition:height 0.1s; }
</style></head>
"""
CINEMA_HTML_PART2 = """<body><div class="video-container" id="videoContainer"><video id="videoPlayer" playsinline autoplay><source src="/stream/__ID__" type="video/mp4" /></video><div id="brightnessOverlay"></div><div id="loadingSpinner" class="loader-overlay"><div class="morph-loader"></div></div>
<div class="tap-zone tap-left" id="zoneLeft"></div><div class="tap-zone tap-right" id="zoneRight"></div>
<div id="skipLeft" class="skip-indicator skip-left"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M11 18V6l-8.5 6 8.5 6zm.5-6l8.5 6V6l-8.5 6z"/></svg> 15s</div>
<div id="skipRight" class="skip-indicator skip-right">15s <svg viewBox="0 0 24 24" width="24" height="24"><path d="M4 18l8.5-6L4 6v12zm9-12v12l8.5-6L13 6z"/></svg></div>
<div id="gestureUI" class="gesture-ui" style="left:30px;"><svg id="gestureIcon" viewBox="0 0 24 24"></svg><div class="gesture-bar-bg"><div id="gestureBar" class="gesture-bar-fill" style="height:50%;"></div></div></div>
<div class="controls-overlay active" id="controls">
    <div class="top-bar"><div class="top-left" onclick="exitCinema()"><svg viewBox="0 0 24 24" width="28" height="28" fill="white"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/></svg><div style="display:flex; flex-direction:column; margin-left:10px;"><span style="font-family:'Rozha One',serif; font-weight:bold; font-size:18px;" class="truncate">__TITLE__</span><span style="font-size:11px; color:#aaa;">High-Tech Player</span></div></div><div class="top-right"><button class="icon-btn" id="infoBtn"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z"/></svg></button><button class="icon-btn" id="gearBtn"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.06-.94l2.03-1.58c.18-.14.23-.41.12-.61l-1.92-3.32c-.12-.22-.37-.29-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54c-.04-.24-.24-.41-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.56-1.62-.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.73 8.87c-.11.2-.07.47.12.61l2.03 1.58c-.04.3-.06.62-.06.94s.02.64.06.94l-2.03 1.58c-.18.14-.23.41-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .43-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.49-.12-.61l-2.03-1.58zM12 15.6c-1.98 0-3.6-1.62-3.6-3.6s1.62-3.6 3.6-3.6 3.6 1.62 3.6 3.6-1.62 3.6-3.6 3.6z"/></svg></button></div></div>
    <div class="center-actions"><div class="center-btn" onclick="skip(-15, event)"><svg viewBox="0 0 24 24" width="30" height="30" fill="white"><path d="M12 5V1L7 6l5 5V7c3.31 0 6 2.69 6 6s-2.69 6-6 6-6-2.69-6-6H4c0 4.42 3.58 8 8 8s8-3.58 8-8-3.58-8-8-8z"/><text x="12" y="16" font-size="7" font-weight="bold" fill="white" text-anchor="middle">15</text></svg></div><div class="center-btn" id="playPauseCenter" style="padding:20px;" onclick="togglePlay(event)"><svg id="playIcon" viewBox="0 0 24 24" width="40" height="40" fill="white" style="display:none;"><path d="M8 5v14l11-7z"/></svg><svg id="pauseIcon" viewBox="0 0 24 24" width="40" height="40" fill="white"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg></div><div class="center-btn" onclick="skip(15, event)"><svg viewBox="0 0 24 24" width="30" height="30" fill="white"><path d="M4 13c0 4.42 3.58 8 8 8s8-3.58 8-8-3.58-8-8-8v-4l-5 5 5 5v-4c3.31 0 6 2.69 6 6s-2.69 6-6 6-6-2.69-6-6H4z"/><text x="12" y="16" font-size="7" font-weight="bold" fill="white" text-anchor="middle">15</text></svg></div></div>
    <div style="width:100%;"><div class="progress-container"><span id="currentTime">0:00</span><input type="range" id="progressBar" value="0" min="0" max="100" step="0.1"><span id="duration">0:00</span></div><div class="bottom-controls"><div style="display:flex; align-items:center; gap:20px; font-weight:bold;" onclick="toggleFit()" class="cursor-pointer active:scale-90 transition"><span id="fitText">FIT</span><svg viewBox="0 0 24 24" width="20" height="20"><path d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zM9 6c0-1.66 1.34-3 3-3s3 1.34 3 3v2H9V6zm9 14H6V10h12v10zm-6-3c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2z"/></svg></div><div style="background:rgba(255,255,255,0.15); padding:5px 15px; border-radius:20px; font-size:12px; color:#ddd;">High-Tech Secured Stream</div><svg viewBox="0 0 24 24" width="24" height="24" onclick="exitCinema()" class="active:scale-75 transition"><path d="M5 16h3v3h2v-5H5v2zm3-8H5v2h5V5H8v3zm6 11h2v-3h3v-2h-5v5zm2-11V5h-2v5h5V8h-3z"/></svg></div></div>
</div>
<div class="settings-overlay" id="settingsOverlay"><div class="settings-modal" id="settingsBox"><div style="padding:15px; border-bottom:1px solid #333; font-weight:bold; display:flex; justify-content:space-between;">Playback Speed <svg id="closeSettings" viewBox="0 0 24 24" width="24" height="24" style="cursor:pointer;"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></div><div id="speedOptions"><div class="menu-item" data-val="0.5">0.5x</div><div class="menu-item active-speed" data-val="1">1x Normal</div><div class="menu-item" data-val="1.25">1.25x</div><div class="menu-item" data-val="1.5">1.5x</div><div class="menu-item" data-val="2">2.0x</div></div></div></div>
<div class="settings-overlay" id="infoModalOverlay"><div class="info-modal-box" id="infoBox"><div class="info-modal-close" id="closeInfo"><svg viewBox="0 0 24 24" width="24" height="24" fill="white"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></div><div class="rozha-title">Class Details</div><div class="rozha-text">__CAPTION__</div></div></div></div>
<script>
const urlParams = new URLSearchParams(window.location.search); const startTime = parseFloat(urlParams.get('t')) || 0;
const video=document.getElementById('videoPlayer'), controls=document.getElementById('controls'), playIcon=document.getElementById('playIcon'), pauseIcon=document.getElementById('pauseIcon'), progressBar=document.getElementById('progressBar'), currentTimeEl=document.getElementById('currentTime'), durationEl=document.getElementById('duration'), loader=document.getElementById('loadingSpinner'), brightnessOverlay=document.getElementById('brightnessOverlay'), gestureUI=document.getElementById('gestureUI'), gestureIcon=document.getElementById('gestureIcon'), gestureBar=document.getElementById('gestureBar');

async function forceLandscape() { try { let e = document.documentElement; if(e.requestFullscreen) await e.requestFullscreen(); if(screen.orientation && screen.orientation.lock) await screen.orientation.lock("landscape"); } catch(err){} video.play(); resetHideTimer(); }
function exitCinema() { if(document.exitFullscreen) document.exitFullscreen(); if(screen.orientation && screen.orientation.unlock) screen.orientation.unlock(); window.location.href = '/player?id=__ID__#t=' + video.currentTime; }
video.addEventListener('loadedmetadata', () => { if(startTime > 0) video.currentTime = startTime; durationEl.textContent = formatTime(video.duration); forceLandscape(); });
const hideLoader = () => { loader.style.opacity = '0'; setTimeout(()=>loader.style.display='none', 300); };
video.addEventListener('canplay', hideLoader); video.addEventListener('playing', hideLoader); video.addEventListener('waiting', () => { loader.style.display='flex'; loader.style.opacity='1'; });
function formatTime(s) { let h=Math.floor(s/3600), m=Math.floor((s%3600)/60), sc=Math.floor(s%60); return (h>0?h+":":"")+(m<10?"0":"")+m+":"+(sc<10?"0":"")+sc; }

let hideTimer; function resetHideTimer() { controls.classList.add('active'); clearTimeout(hideTimer); if(!video.paused) hideTimer = setTimeout(()=>controls.classList.remove('active'), 2500); }
function toggleControls() { if(controls.classList.contains('active')) { controls.classList.remove('active'); clearTimeout(hideTimer); } else { controls.classList.add('active'); resetHideTimer(); } }
function togglePlay(e) { if(e) e.stopPropagation(); video.paused ? video.play() : video.pause(); resetHideTimer(); }
video.addEventListener('play', ()=>{ playIcon.style.display='none'; pauseIcon.style.display='block'; resetHideTimer(); });
video.addEventListener('pause', ()=>{ playIcon.style.display='block'; pauseIcon.style.display='none'; controls.classList.add('active'); clearTimeout(hideTimer); });
video.addEventListener('timeupdate', ()=>{ if(!video.duration)return; let v=(video.currentTime/video.duration)*100; progressBar.value=v; currentTimeEl.textContent=formatTime(video.currentTime); progressBar.style.background=`linear-gradient(to right, #eab308 ${v}%, rgba(255,255,255,0.3) ${v}%)`; });
progressBar.addEventListener('input', (e)=> { video.currentTime=(e.target.value/100)*video.duration; resetHideTimer(); });

let startY=0, startX=0, isSwiping=false, swipeType='', initVol=0, currentBright=1, initBright=1, lastTap=0, tapTimer;
document.getElementById('videoContainer').addEventListener('touchstart', (e) => { if(e.touches.length!==1)return; startX=e.touches[0].clientX; startY=e.touches[0].clientY; isSwiping=false; });
document.getElementById('videoContainer').addEventListener('touchmove', (e) => {
    if(e.touches.length!==1)return; let curX=e.touches[0].clientX, curY=e.touches[0].clientY, dx=curX-startX, dy=startY-curY;
    if(!isSwiping && Math.abs(dy)>20 && Math.abs(dy)>Math.abs(dx)) {
        isSwiping=true; initVol=video.volume;
        if(startX > window.innerWidth/2) { swipeType='vol'; gestureUI.style.left='auto'; gestureUI.style.right='30px'; gestureIcon.innerHTML='<path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/>'; }
        else { swipeType='bri'; gestureUI.style.right='auto'; gestureUI.style.left='30px'; gestureIcon.innerHTML='<path d="M12 7c-2.76 0-5 2.24-5 5s2.24 5 5 5 5-2.24 5-5-2.24-5-5-5zM2 13h2c.55 0 1-.45 1-1s-.45-1-1-1H2c-.55 0-1 .45-1 1s.45 1 1 1zM11 2v2c0 .55.45 1 1 1s1-.45 1-1V2c0-.55-.45-1-1-1s-1 .45-1 1zm0 18v2c0 .55.45 1 1 1s1-.45 1-1v-2c0-.55-.45-1-1-1s-1 .45-1 1z"/>'; }
        gestureUI.style.opacity=1;
    }
    if(isSwiping) { let change = dy/(window.innerHeight*0.6); if(swipeType==='vol') { let v=Math.max(0,Math.min(1,initVol+change)); video.volume=v; gestureBar.style.height=(v*100)+'%'; } else { currentBright=Math.max(0.1,Math.min(1,initBright+change)); brightnessOverlay.style.opacity=1-currentBright; gestureBar.style.height=(currentBright*100)+'%'; } }
});
document.getElementById('videoContainer').addEventListener('touchend', (e) => { if(isSwiping) { isSwiping=false; if(swipeType==='bri') initBright=currentBright; setTimeout(()=>gestureUI.style.opacity=0, 300); } });

document.getElementById('videoContainer').addEventListener('click', (e) => {
    if(e.target.closest('.center-actions') || e.target.closest('.bottom-controls') || e.target.closest('.top-bar') || e.target.closest('.settings-overlay')) return;
    let now = Date.now();
    if(now - lastTap < 300) {
        clearTimeout(tapTimer); let isRight = e.clientX > window.innerWidth / 2; skip(isRight ? 15 : -15, e, true); lastTap = 0;
    } else {
        lastTap = now; tapTimer = setTimeout(() => { toggleControls(); forceLandscape(); }, 300);
    }
});

window.skip = function(sec, e, isDoubleTap=false) {
    if(e) e.stopPropagation(); video.currentTime = Math.max(0, Math.min(video.duration, video.currentTime + sec));
    controls.classList.add('active'); resetHideTimer();
    if(isDoubleTap && e) { showRipple(e.clientX, e.clientY); let ind = sec > 0 ? document.getElementById('skipRight') : document.getElementById('skipLeft'); ind.style.opacity=1; clearTimeout(ind.t); ind.t=setTimeout(()=>ind.style.opacity=0,500); }
}
function showRipple(x, y) { let circle = document.createElement('div'); circle.className='ripple-fx'; circle.style.left=x+'px'; circle.style.top=y+'px'; document.body.appendChild(circle); setTimeout(()=>circle.remove(), 500); }
window.toggleFit = function() { video.classList.toggle('video-fill'); document.getElementById('fitText').innerText = video.classList.contains('video-fill') ? 'FILL' : 'FIT'; resetHideTimer(); }

document.getElementById('gearBtn').onclick = (e)=>{ e.stopPropagation(); document.getElementById('settingsOverlay').classList.add('active'); controls.classList.remove('active'); clearTimeout(hideTimer); };
document.getElementById('closeSettings').onclick = ()=>{ document.getElementById('settingsOverlay').classList.remove('active'); resetHideTimer(); controls.classList.add('active');};
document.getElementById('infoBtn').onclick = (e)=>{ e.stopPropagation(); document.getElementById('infoModalOverlay').classList.add('active'); controls.classList.remove('active'); clearTimeout(hideTimer); video.pause(); };
document.getElementById('closeInfo').onclick = ()=>{ document.getElementById('infoModalOverlay').classList.remove('active'); resetHideTimer(); controls.classList.add('active');};
document.querySelectorAll('.menu-item').forEach(opt => { opt.onclick = function(e) { e.stopPropagation(); video.playbackRate = parseFloat(this.dataset.val); document.querySelectorAll('.menu-item').forEach(o => o.classList.remove('active-speed')); this.classList.add('active-speed'); document.getElementById('settingsOverlay').classList.remove('active'); resetHideTimer(); controls.classList.add('active'); }; });
</script></body></html>"""
@routes.get('/')
async def index_page(request): return web.Response(text=HOME_HTML, content_type='text/html')

@routes.get('/thumb/{id}')
async def serve_thumbnail(request):
    class_id = request.match_info['id']
    if class_id in thumb_cache: return web.Response(body=thumb_cache[class_id], content_type='image/jpeg')
    try:
        msg = await client.get_messages(CHANNEL_USERNAME, ids=get_real_id(class_id))
        if msg and getattr(msg, 'media', None):
            t = await client.download_media(msg.media, file=bytes, thumb=-1)
            if t:
                thumb_cache[class_id] = t
                return web.Response(body=t, content_type='image/jpeg')
    except: pass
    raise web.HTTPFound('https://via.placeholder.com/300x200.png?text=No+Preview')

@routes.get('/player')
async def old_player_page(request):
    class_id = request.query.get('id', '1')
    msg_id = get_real_id(class_id)
    caption_text = "Details unavailable."
    try:
        msg = await client.get_messages(CHANNEL_USERNAME, ids=msg_id)
        if msg and msg.message: caption_text = msg.message.replace('\n', '<br>')
    except: pass
    html = STANDARD_PLAYER_HTML.replace("__ID__", str(class_id)).replace("__CAPTION__", caption_text)
    return web.Response(text=html, content_type='text/html')

@routes.get('/cinema')
async def cinema_page(request):
    class_id = request.query.get('id', '1')
    msg_id = get_real_id(class_id)
    caption_text = "Details unavailable."
    topic_title = f"🏷️ Class {class_id}"
    try:
        msg = await client.get_messages(CHANNEL_USERNAME, ids=msg_id)
        if msg and msg.message:
            lines =[line.strip() for line in msg.message.split('\n') if line.strip()]
            for i, line in enumerate(lines):
                if "अवधि" in line or "duration" in line.lower():
                    if i > 0: topic_title = lines[i-1]
                    break
            caption_text = msg.message.replace('\n', '<br>')
    except: pass
    final_html = CINEMA_HTML_PART1 + CINEMA_HTML_PART2
    final_html = final_html.replace("__TITLE__", topic_title).replace("__ID__", str(class_id)).replace("__CAPTION__", caption_text)
    return web.Response(text=final_html, content_type='text/html')

@routes.get('/stream/{id}')
async def stream_video(request):
    try:
        class_id = request.match_info['id']
        msg_id = get_real_id(class_id)
        msg = await client.get_messages(CHANNEL_USERNAME, ids=msg_id)
        if not msg or not msg.media: return web.Response(status=404)
        file_size = msg.file.size
        range_header = request.headers.get('Range')
        from_bytes, until_bytes = 0, file_size - 1
        if range_header:
            try: bytes_range = range_header.replace('bytes=', '').split('-'); from_bytes = int(bytes_range[0]); until_bytes = int(bytes_range[1]) if len(bytes_range)>1 and bytes_range[1] else until_bytes
            except: pass
        chunk_size = (until_bytes - from_bytes) + 1
        resp = web.StreamResponse(status=206, headers={'Content-Type':'video/mp4','Content-Range':f'bytes {from_bytes}-{until_bytes}/{file_size}','Accept-Ranges':'bytes','Content-Length':str(chunk_size)})
        await resp.prepare(request)
        async for chunk in client.iter_download(msg.media, offset=from_bytes, request_size=512*1024):
            try: await resp.write(chunk)
            except: break
            from_bytes += len(chunk)
            if from_bytes > until_bytes: break
        return resp
    except: return web.Response(status=500)

async def main():
    await client.start()
    app = web.Application()
    app.add_routes(routes)
    cors = aiohttp_cors.setup(app, defaults={"*": aiohttp_cors.ResourceOptions(allow_credentials=True, expose_headers="*", allow_headers="*")})
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    print(f"🚀 ULTRA PREMIUM APP LIVE ON PORT {port}")
    await client.run_until_disconnected()

if __name__ == '__main__':
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try: loop.run_until_complete(main())
    except KeyboardInterrupt: pass
