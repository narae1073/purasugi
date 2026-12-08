// 생성 파일 — keyboard/layout.py를 고칠 것
#pragma once
struct PurasugiKey { int code; const char *lower; const char *upper; };
static const PurasugiKey PURASUGI_KEYS[] = {
    {24, "ㅂ", "ﾲ"},  // KeyQ
    {25, "ㅈ", "ﾸ"},  // KeyW
    {26, "ㄷ", "ﾧ"},  // KeyE
    {27, "ㄱ", "ﾡ"},  // KeyR
    {28, "ㅅ", "ﾵ"},  // KeyT
    {29, "ㅛ", "ￒ"},  // KeyY
    {30, "ㅕ", "ￊ"},  // KeyU
    {31, "ㅑ", "ￄ"},  // KeyI
    {32, "ㅐ", "ￃ"},  // KeyO
    {33, "ㅔ", "ￇ"},  // KeyP
    {34, "ㅒ", "ￅ"},  // BracketLeft
    {35, "ㅖ", "ￋ"},  // BracketRight
    {38, "ㅁ", "ﾱ"},  // KeyA
    {39, "ㄴ", "ﾤ"},  // KeyS
    {40, "ㅇ", "ﾷ"},  // KeyD
    {41, "ㄹ", "ﾩ"},  // KeyF
    {42, "ㅎ", "ﾾ"},  // KeyG
    {43, "ㅗ", "ￌ"},  // KeyH
    {44, "ㅓ", "ￆ"},  // KeyJ
    {45, "ㅏ", "ￂ"},  // KeyK
    {46, "ㅣ", "ￜ"},  // KeyL
    {52, "ㅋ", "ﾻ"},  // KeyZ
    {53, "ㅌ", "ﾼ"},  // KeyX
    {54, "ㅊ", "ﾺ"},  // KeyC
    {55, "ㅍ", "ﾽ"},  // KeyV
    {56, "ㅠ", "ￗ"},  // KeyB
    {57, "ㅜ", "ￓ"},  // KeyN
    {58, "ㅡ", "ￚ"},  // KeyM
};
