using UnrealBuildTool;

public class JinCi : ModuleRules
{
    public JinCi(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] { "Slate", "SlateCore" });
        if (Target.bBuildEditor && Target.Platform == UnrealTargetPlatform.Mac)
            PrivateDependencyModuleNames.AddRange(new[] { "RHI", "RenderCore" });
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "ApplicationCore", "ProceduralMeshComponent" });
    }
}
