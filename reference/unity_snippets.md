# Unity_RunCommand snippets

Every command is one class `internal class CommandScript : IRunCommand` with `public void Execute(ExecutionResult result)`. Use `result.Log(...)` for output. Keep one logical step per command and log the final rects so the next step can be planned from facts. Avoid long texture imports in one call (the MCP pipe can drop; wait and reconnect).

UI Extensions types are resolved by name, never by GUID:

```csharp
static System.Type T(string fullName) {
    foreach (var a in System.AppDomain.CurrentDomain.GetAssemblies()) { var t = a.GetType(fullName); if (t != null) return t; }
    return null;
}
// T("UnityEngine.UI.Extensions.Gradient2"), T("UnityEngine.UI.Extensions.UIParticleSystem")
```

## Probe the project

```csharp
using UnityEngine; using UnityEditor;
internal class CommandScript : IRunCommand {
  public void Execute(ExecutionResult result) {
    result.Log("Unity {0} | {1} | colour space {2} | pipeline {3}", Application.unityVersion, Application.productName,
      PlayerSettings.colorSpace, UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline);
  }
}
```

## Dump a prefab (template study)

```csharp
using UnityEngine; using UnityEditor; using UnityEngine.UI;
internal class CommandScript : IRunCommand {
  public void Execute(ExecutionResult result) {
    var path = "Assets/.../Sibling.prefab";
    var root = PrefabUtility.LoadPrefabContents(path);
    foreach (var rt in root.GetComponentsInChildren<RectTransform>(true)) {
      var img = rt.GetComponent<Image>();
      var tmp = rt.GetComponent<TMPro.TMP_Text>();
      string what = img ? string.Format("Image {0} {1} ppuMul {2} col #{3}", img.sprite ? img.sprite.name : "-", img.type, img.pixelsPerUnitMultiplier, ColorUtility.ToHtmlStringRGBA(img.color))
                  : tmp ? string.Format("TMP '{0}' {1}/{2} {3}", tmp.text, tmp.font ? tmp.font.name : "-", tmp.fontSharedMaterial ? tmp.fontSharedMaterial.name : "-", tmp.fontSize) : "";
      result.Log("{0} pos {1} size {2} anch {3}-{4} {5}", AnimationUtility.CalculateTransformPath(rt, root.transform), rt.anchoredPosition, rt.sizeDelta, rt.anchorMin, rt.anchorMax, what);
    }
    foreach (var c in root.GetComponents<Component>()) result.Log("root component {0}", c.GetType().FullName);
    PrefabUtility.UnloadPrefabContents(root);
  }
}
```

## Place / slice / tint (edit an existing prefab)

```csharp
using UnityEngine; using UnityEditor; using UnityEngine.UI;
internal class CommandScript : IRunCommand {
  struct N { public string name, sprite; public float x, y, w, h; public Image.Type type; public float mul; public string hex; }
  public void Execute(ExecutionResult result) {
    var path = "Assets/.../Target.prefab";
    var root = PrefabUtility.LoadPrefabContents(path);
    var nodes = new[] {
      new N{ name="Bg-Panel", sprite="Assets/.../Circle-M.png", x=0, y=40, w=900, h=1100, type=Image.Type.Sliced, mul=126f/48f, hex="6640ABFF" },
      new N{ name="Btn-Play", sprite="Assets/.../GreenButtonNormal-Dark.png", x=0, y=-520, w=560, h=170, type=Image.Type.Sliced, mul=1, hex="FFFFFFFF" },
    };
    int sibling = 0;
    foreach (var n in nodes) {
      var t = root.transform.Find(n.name);
      var go = t ? t.gameObject : new GameObject(n.name, typeof(RectTransform), typeof(Image));
      if (!t) go.transform.SetParent(root.transform, false);
      var rt = (RectTransform)go.transform;
      rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(.5f, .5f);
      rt.anchoredPosition = new Vector2(n.x, n.y); rt.sizeDelta = new Vector2(n.w, n.h);
      rt.localRotation = Quaternion.identity; rt.localScale = Vector3.one;
      var img = go.GetComponent<Image>();
      img.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(n.sprite);   // multi-sprite texture: LoadAllAssetsAtPath + pick by name
      img.type = n.type; img.pixelsPerUnitMultiplier = n.mul; img.preserveAspect = false;
      Color c; ColorUtility.TryParseHtmlString("#" + n.hex, out c); img.color = c;
      img.raycastTarget = n.name.StartsWith("Btn");
      rt.SetSiblingIndex(sibling++);
      if (img.sprite == null) result.LogWarning("missing sprite " + n.sprite);
    }
    PrefabUtility.SaveAsPrefabAsset(root, path);
    foreach (RectTransform c in root.transform) result.Log("{0} {1} {2}", c.name, c.anchoredPosition, c.sizeDelta);
    PrefabUtility.UnloadPrefabContents(root);
  }
}
```

Corner radius r on `Circle-M` (radius 126): `mul = 126f / r`. Sprite by name inside a multi-sprite texture:

```csharp
Sprite Find(string texPath, string spriteName) {
  foreach (var o in AssetDatabase.LoadAllAssetsAtPath(texPath)) { var s = o as Sprite; if (s && s.name == spriteName) return s; }
  return null;
}
```

## Fill a custom script list (e.g. ThemeImages)

```csharp
var theme = root.GetComponent("SpecialMetaMMButtonTheme");
var so = new SerializedObject(theme); var arr = so.FindProperty("ThemeImages");
arr.ClearArray();
for (int i = 0; i < images.Count; i++) { arr.InsertArrayElementAtIndex(i); arr.GetArrayElementAtIndex(i).objectReferenceValue = images[i]; }
so.ApplyModifiedPropertiesWithoutUndo();
```

## Gradient2

```csharp
var g2 = go.AddComponent(T("UnityEngine.UI.Extensions.Gradient2"));
var so = new SerializedObject(g2);
so.FindProperty("_gradientType").enumValueIndex = 1;   // 0 Horizontal, 1 Vertical (time 0 = bottom)
so.FindProperty("_blendMode").enumValueIndex = 2;      // Multiply
so.FindProperty("_modifyVertices").boolValue = true;
so.FindProperty("_offset").floatValue = 0f;
so.FindProperty("_zoom").floatValue = 1f;
var grad = new Gradient();
grad.SetKeys(new[]{ new GradientColorKey(bottom, 0f), new GradientColorKey(top, 1f) },
             new[]{ new GradientAlphaKey(1f, 0f), new GradientAlphaKey(1f, 1f) });
so.FindProperty("_effectGradient").gradientValue = grad;
so.ApplyModifiedPropertiesWithoutUndo();
```
(Image colour white, sprite `Circle-M` sliced.)

## TMP text

```csharp
var tmp = go.AddComponent<TMPro.TextMeshProUGUI>();
tmp.font = AssetDatabase.LoadAssetAtPath<TMPro.TMP_FontAsset>("Assets/.../LilitaOne-Regular SDF.asset");
tmp.fontSharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Assets/.../LilitaOne-Regular SDF Underlay.mat"); // existing only
tmp.text = "<color=#FFE36B>RECEIVE</color> 300 COINS";
tmp.fontSize = 64; tmp.characterSpacing = 0; tmp.alignment = TMPro.TextAlignmentOptions.Center;
tmp.enableWordWrapping = false; tmp.raycastTarget = false;
// vertical gradient: tmp.enableVertexGradient = true; tmp.colorGradient = new TMPro.VertexGradient(top, top, bottom, bottom);
```

## Render prefab to PNG (for mock_compare)

```csharp
using UnityEngine; using UnityEditor; using UnityEngine.UI;
internal class CommandScript : IRunCommand {
  public void Execute(ExecutionResult result) {
    string path = "Assets/.../Target.prefab", outPng = "C:/.../render.png";
    int W = 1125, H = 2436; Color bg = new Color(0.27f, 0.16f, 0.43f, 1); // mock background (or grey)
    var camGo = new GameObject("ufx_cam"); var cam = camGo.AddComponent<Camera>();
    cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = bg; cam.orthographic = true;
    var canvasGo = new GameObject("ufx_canvas", typeof(Canvas), typeof(CanvasScaler));
    var canvas = canvasGo.GetComponent<Canvas>(); canvas.renderMode = RenderMode.ScreenSpaceCamera; canvas.worldCamera = cam; canvas.planeDistance = 10;
    var sc = canvasGo.GetComponent<CanvasScaler>(); sc.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; sc.referenceResolution = new Vector2(W, H); sc.matchWidthOrHeight = 1;
    var inst = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(path));
    inst.transform.SetParent(canvasGo.transform, false);
    var own = inst.GetComponent<Canvas>(); if (own) { own.renderMode = RenderMode.ScreenSpaceCamera; own.worldCamera = cam; }
    var rtex = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
    cam.targetTexture = rtex; Canvas.ForceUpdateCanvases(); cam.Render();
    RenderTexture.active = rtex; var tex = new Texture2D(W, H, TextureFormat.RGBA32, false);
    tex.ReadPixels(new Rect(0, 0, W, H), 0, 0); tex.Apply(); RenderTexture.active = null;
    System.IO.File.WriteAllBytes(outPng, tex.EncodeToPNG());
    cam.targetTexture = null; Object.DestroyImmediate(rtex); Object.DestroyImmediate(tex);
    Object.DestroyImmediate(inst); Object.DestroyImmediate(canvasGo); Object.DestroyImmediate(camGo);
    result.Log("rendered {0}", outPng);
  }
}
```
Note (FUZIO): in URP, if `cam.Render()` gives an empty image use `RenderPipeline.SubmitRenderRequest(cam, new RenderPipeline.StandardRequest{ destination = rtex })`. Render in an empty preview scene (`EditorSceneManager.NewPreviewScene`) when the open scene has other cameras/canvases that would draw on top. **Status: draft – verify on first use and note fixes here.**

## YAML fallback (only when Unity MCP is unavailable and Ali agreed)

- Keep the file's line endings (`\r\n` in HexaSort prefabs) and write with `newline=''`.
- Edit by `fileID` blocks (`--- !u!<class> &<id>`); a new object = clone a sibling's GameObject + components with fresh unique 18–19 digit ids, rename, update the parent's `m_Children` and order.
- Sprite reference: `m_Sprite: {fileID: 21300000, guid: <meta guid>, type: 3}` for single-sprite textures; multi-sprite textures use the sprite's internal id from the `.meta`.
- Validate afterwards: parse all documents (strip `--- !u!` tags, PyYAML), every referenced fileID exists, every animated path exists. Tell Ali the result is unverified in Unity.
