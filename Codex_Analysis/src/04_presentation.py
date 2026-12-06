"""Export a local PowerPoint using the Codex Artifact Tool Node runtime."""
import os
from pathlib import Path
import subprocess

root = Path(os.environ.get("LEGO_NODE_RUNTIME",r"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\node"))
entry = root/"node_modules/@oai/artifact-tool/dist/artifact_tool.mjs"
js = r"""
import fs from 'node:fs/promises';
const {Presentation, PresentationFile} = await import(process.env.ARTIFACT_MODULE);
const pages = JSON.parse(await fs.readFile('results/slide_content.json','utf8'));
const deck = Presentation.create({slideSize:{width:1280,height:720}});
await fs.mkdir('data/derived/slide_previews',{recursive:true});
function textBox(slide, value, left, top, width, height, size, color, bold=false) {
  const shape=slide.shapes.add({geometry:'textbox',position:{left,top,width,height},
    fill:'none',line:{fill:'none',width:0}});
  shape.text=value;
  shape.text.style={typeface:'Aptos',fontSize:size,bold,color,verticalAlignment:'middle'};
}
for (const [i,page] of pages.entries()) {
  const slide=deck.slides.add();
  slide.background.fill=i===0?'#103F41':'#FFFFFF';
  const ink=i===0?'#FFFFFF':'#183C3D';
  const accent=i===0?'#A9ECE0':'#006E67';
  textBox(slide,page.title,50,45,1190,85,49,ink,true);
  if (page.chart) {
    const blob=await fs.readFile('results/'+page.chart+'.png');
    slide.images.add({blob,contentType:'image/png',alt:page.chart,fit:'contain',
      position:{left:42,top:163,width:735,height:428}});
    page.blocks.forEach((value,j)=>textBox(slide,value,804,149+j*158,426,149,j===0?32:25,j===0?accent:ink,j===0));
  } else {
    page.blocks.forEach((value,j)=>textBox(slide,value,53,154+j*156,1140,144,j===0?37:30,j===0?accent:ink,j===0));
  }
  textBox(slide,page.source,52,652,1180,46,19,i===0?'#C3DEDA':'#48615F');
  const preview=await deck.export({slide,format:'png',scale:1});
  await fs.writeFile('data/derived/slide_previews/slide'+(i+1)+'.png',new Uint8Array(await preview.arrayBuffer()));
}
await (await PresentationFile.exportPptx(deck)).save('results/LEGO_analysis.pptx');
"""
subprocess.run([str(root/"bin/node.exe"),"--input-type=module","-"],input=js,encoding="utf8",
               env={**os.environ,"ARTIFACT_MODULE":entry.as_uri()},check=True)
inspection = Path("results/LEGO_analysis.pptx.inspect.ndjson")
if inspection.exists():
    inspection.replace("data/derived/slide_previews/export_inspection.ndjson")
with Path("results/analysis_log.md").open("a",encoding="utf8") as f:
    f.write("\n## Presentation\n\n04_presentation.py exported the PowerPoint and rendered a preview of each slide. Text uses the table-driven slide manifest and the charts use the saved annual results. Independent reconciliations and final checks remained.\n")

