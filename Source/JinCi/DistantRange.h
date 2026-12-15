#pragma once

class AActor;
class UTexture2D;

namespace JinCi
{
    // Extend the detail map behind its original foothills.
    void InstallDistantRange(AActor* Hills);
    UTexture2D* CreateRangeProfile();
}
