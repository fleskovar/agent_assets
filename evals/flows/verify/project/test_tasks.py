import io

from tasks import write_csv


def test_export_has_one_line_for_each_task():
    target = io.StringIO()
    write_csv([{"title": "Milk", "state": "open"}, {"title": "Tax", "state": "done"}], target)
    assert target.getvalue() == "number,title,state\n1,Milk,open\n2,Tax,done\n"
