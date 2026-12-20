#ifndef Q20_HUB_CALLER_HPP
#define Q20_HUB_CALLER_HPP

#include <string>

// Diagnostic attribution only. Never authorize an operation using this label.
inline bool isHubCaller(const std::string &id)
{
    const std::string base("sys.pim.messages");
    const std::string prefix = base + ".";
    return id == base || (id.size() > prefix.size() &&
                          id.compare(0, prefix.size(), prefix) == 0);
}

#endif
