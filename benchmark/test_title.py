"""Kiểm tra nhẹ, không cần tải mô hình. Chạy python -m unittest benchmark.test_title."""
import unittest
from . import full, score_title, title_trial


class TitleTrialTests(unittest.TestCase):
    def test_confirmation(self):
        self.assertTrue(full.is_confirmation("A lớn tuổi hơn B, PHẢI KHÔNG?"))
        self.assertFalse(full.is_confirmation("Ai từng nói ‘phải không’ trong phim?"))
        self.assertFalse(full.is_confirmation("A sinh năm nào?"))

    def test_phrase_boundary_and_stable_order(self):
        names = ["Anh", "Real", "Thành phố Huế", "Thành phố", "Anh Quốc", "Hà Nội"]
        self.assertEqual(full.title_order("THÀNH PHỐ Huế, Anh Quốc gia?", names),
                         ["Thành phố Huế", "Thành phố", "Anh Quốc", "Anh", "Real", "Hà Nội"])
        self.assertEqual(full.title_order("Hà NộiX", names), names)

    def test_scope(self):
        questions, base, order, changed = title_trial.source()
        self.assertEqual(len(questions), 200)
        self.assertEqual(len(changed), 88)
        self.assertTrue(all(set(q)=={"id","question","passages"} for q in changed))
        for q in questions:
            uid=q["id"]
            old=base[uid]["trace"]["ranking"]
            self.assertCountEqual(old,order[uid])
            if q not in changed:
                self.assertEqual(old[:4],order[uid][:4])

    def test_cache_exact_and_extraction_only(self):
        calls=[]
        class Model:
            def generate(self,*args):
                calls.append(args)
                return len(calls)
        model=Model()
        cache=full.enable_extraction_cache(model,"extract")
        self.assertEqual(model.generate("doc","extract",640),1)
        self.assertEqual(model.generate("doc","extract",640),1)
        self.assertEqual(model.generate("doc","extract",192),2)
        self.assertEqual(model.generate("different","extract",640),3)
        self.assertEqual(model.generate("doc","plan",192),4)
        self.assertEqual(model.generate("doc","plan",192),5)
        self.assertEqual(model.generate("doc"),6)
        self.assertEqual(model.generate("doc"),7)
        self.assertEqual(cache.cache_info().hits,1)
        cache.cache_clear()
        self.assertEqual(model.generate("doc","extract",640),8)

    def test_route_only_after_refusal(self):
        base=dict(prediction="không",retrieved_titles=list("abcd"),elapsed_seconds=1)
        third=dict(prediction="đúng",retrieved_titles=list("abce"),elapsed_seconds=8)
        row=dict(baseline=base,v3=third)
        self.assertIs(score_title.route(row),base)
        base["prediction"]="Không đủ thông tin."
        out=score_title.route(row)
        self.assertEqual(out["retrieved_titles"],list("abcde"))
        self.assertEqual(out["elapsed_seconds"],9)
        self.assertEqual(out["prediction"],"đúng")
        self.assertEqual(len(base["retrieved_titles"]),4)
        self.assertEqual(full.replay_four(row)["prediction"],base["prediction"])
        third["retrieved_titles"]=list("ab")
        self.assertEqual(full.replay_four(row)["prediction"],"đúng")
        self.assertEqual(full.replay_four(row)["retrieved_titles"],list("abcd"))


if __name__=="__main__":
    unittest.main()
