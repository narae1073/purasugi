// 풀어쓰기 입력기 (fcitx5 애드온)
//
// 키보드 배열(XKB)에 의존하지 않고 물리 키 위치(키코드)와 Shift/Caps Lock 상태만 보고
// 자모를 바로 입력한다. 조합(ㄱ+ㅏ→가)은 하지 않는다. 키 하나 = 자모 하나.
//   소문자 = 호환 자모 (ㄱ U+3131…),  대문자 = 반각 자모 (ﾡ U+FFA1…, ㆁ만 U+114C)
// ㅑ 자리 같은 키는 두 글자(ㅇㅏ)를 낸다: 첫 글자는 Shift·Caps Lock, 나머지는 Caps Lock만 따른다
// (영어처럼 Shift+ㅑ → "Ya", Caps Lock → "YA").
// 배열표 layout_table.h 는 keyboard/layout.py 가 생성한다.
#include <fcitx/addonfactory.h>
#include <fcitx/addoninstance.h>
#include <fcitx/addonmanager.h>
#include <fcitx/event.h>
#include <fcitx/inputcontext.h>
#include <fcitx/inputmethodengine.h>
#include <fcitx-utils/key.h>

#include <string>

#include "layout_table.h"

namespace {

class PurasugiEngine final : public fcitx::InputMethodEngineV2 {
public:
    void keyEvent(const fcitx::InputMethodEntry &, fcitx::KeyEvent &event) override {
        if (event.isRelease()) {
            return;
        }
        const fcitx::Key &raw = event.rawKey();
        const fcitx::KeyStates states = raw.states();
        // 단축키(Ctrl+C 등)는 그대로 앱에 넘긴다
        if (states.test(fcitx::KeyState::Ctrl) || states.test(fcitx::KeyState::Alt) ||
            states.test(fcitx::KeyState::Super)) {
            return;
        }
        for (const auto &k : PURASUGI_KEYS) {
            if (k.code == raw.code()) {
                // 영어와 같음: Shift 또는 Caps Lock → 대문자, 둘 다 → 소문자
                const bool caps = states.test(fcitx::KeyState::CapsLock);
                const bool upper = states.test(fcitx::KeyState::Shift) != caps;
                std::string text = upper ? k.first_upper : k.first_lower;
                text += caps ? k.rest_upper : k.rest_lower;
                event.inputContext()->commitString(text);
                event.filterAndAccept();
                return;
            }
        }
        // 그 밖의 키(숫자, 문장부호, 공백, 지우기 등)는 그대로 통과
    }
};

class PurasugiFactory final : public fcitx::AddonFactory {
    fcitx::AddonInstance *create(fcitx::AddonManager *) override { return new PurasugiEngine; }
};

} // namespace

FCITX_ADDON_FACTORY_V2_BACKWARDS(purasugi, PurasugiFactory)
