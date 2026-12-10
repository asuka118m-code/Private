# 016 録画用のデータ：本人の料理6品（投稿済みの写真）と、しょうが焼きのレシピ全文。
# 感想はパートナーからのモック（要確認3）、自分のコメントは本人が実際に残している味のメモの文言（要確認4）
# 使い方: python3 -I mkbackup.py <出力フォルダ> → <出力フォルダ>/backup.json
import json, base64, subprocess, time, sys
S=sys.argv[1]
R='/home/user/Private/'
items=[
 ("r1","豚バラのしょうが焼き","posts/photo-011-shogayaki/photo-4x5.jpg"),
 ("r2","塩豚ポッサム","reels/jobs/010-bossam/frames/12.jpg"),
 ("r3","豚肉の青のりチーズピカタ","posts/photo-008-piccata/photo-4x5.jpg"),
 ("r4","残りカレーのリゾット","reels/jobs/007-curry-risotto/18-finished-plate.jpg"),
 ("r5","チキンのトマト煮","posts/photo-006-chicken-tomato/photo-4x5.jpg"),
 ("r6","オムライス","reels/jobs/005-photo-omurice/omurice-4x5.jpg"),
]
now=int(time.time()*1000); recipes=[]; images=[]
for i,(rid,title,p) in enumerate(items):
    out=f"{S}/img_{rid}.jpg"
    subprocess.run(["ffmpeg","-v","error","-y","-i",R+p,"-vf","scale=900:-2","-q:v","4",out],check=True)
    iid="img-"+rid
    images.append({"id":iid,"type":"image/jpeg","data":base64.b64encode(open(out,'rb').read()).decode()})
    recipes.append({"id":rid,"title":title,"servings":"","ingredients":[],"steps":[],"sourceUrl":"","sourceImageIds":[],
      "photoIds":[iid],"coverImageId":iid,"categoryIds":[],"cookedDates":[],"memo":"","comments":[],
      "createdAt":now-i*86400000*2,"updatedAt":now-i*86400000*2})
# 作った日（仮の日付。012 と同じ）
dates={"r1":"2026-12-06","r2":"2026-12-05","r3":"2026-12-04","r4":"2026-12-02","r5":"2026-11-30","r6":"2026-11-28"}
for x in recipes: x["cookedDates"]=[dates[x["id"]]]
r=recipes[0]
r["servings"]="2人分"
r["ingredients"]=[{"name":"豚バラ薄切り肉","amount":"200g"},{"name":"玉ねぎ","amount":"1/2個"},{"name":"生姜チューブ","amount":"1/4本"},
 {"name":"キャベツの千切り","amount":"好きなだけ"},{"name":"塩、こしょう、小麦粉","amount":"適量"},{"name":"サラダ油","amount":"大さじ1/2"},
 {"name":"しょうゆ","amount":"大さじ1.5","mark":"A"},{"name":"本みりん","amount":"大さじ1.5","mark":"A"},{"name":"酒","amount":"大さじ1","mark":"A"},{"name":"砂糖","amount":"大さじ1","mark":"A"}]
r["steps"]=["Aと生姜チューブを合わせておく。玉ねぎはくし切りにする。豚バラ薄切り肉は食べやすい大きさに切り、塩、こしょうをふり小麦粉を薄くまぶす。",
 "フライパンにサラダ油を引いて中火で熱し、豚バラ肉と玉ねぎを加えて5〜6分炒める。",
 "1で合わせたAのたれを加えて中火で1分ほど煮絡める。器にキャベツの千切りを添え、しょうが焼きを盛りつける。"]
r["favorite"]=True
r["comments"]=[
 {"id":"c3","createdAt":now-3600000,"text":"美味しかった","author":"パートナー","shared":True},
 {"id":"c2","createdAt":now-86400000*3,"text":"醤油入れすぎた"},
 {"id":"c1","createdAt":now-86400000*9,"text":"少ししょっぱかったな"},
]
json.dump({"app":"recipe-app","version":2,"exportedAt":"2026-12-10T00:00:00Z","recipes":recipes,"categories":[],"images":images},open(f"{S}/backup.json","w"),ensure_ascii=False)
print("ok")
