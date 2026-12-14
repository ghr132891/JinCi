#pragma once
#include "CoreMinimal.h"

// Compare the room in Development builds with identical actors and gameplay.
namespace AltarView
{
    inline bool Original()
    {
#if UE_BUILD_SHIPPING
        return false;
#else
        static const bool Legacy=FParse::Param(FCommandLine::Get(),TEXT("JinCiOldAltar"));
        return Legacy;
#endif
    }
}
