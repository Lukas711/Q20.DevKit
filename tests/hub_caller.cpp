#include "HubCaller.hpp"
#include <cassert>

int main() {
    assert(isHubCaller("sys.pim.messages"));
    assert(isHubCaller("sys.pim.messages.testInstall123"));
    assert(!isHubCaller("sys.pim.messages."));
    assert(!isHubCaller("sys.pim.messages2.testInstall123"));
    assert(!isHubCaller("org.q20devkit.hubcheck.testInstall123"));
    assert(!isHubCaller("other.sys.pim.messages.testInstall123"));
    assert(!isHubCaller(""));
}
