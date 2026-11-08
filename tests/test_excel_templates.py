from io import BytesIO

import pytest
from openpyxl import load_workbook


@pytest.mark.parametrize("kind,sheet_name,filename", [
    ("routine", "Rutina", "rutina-fitlife.xlsx"),
    ("diet", "Dieta", "dieta-fitlife.xlsx"),
])
def test_download_edit_preview_and_import_template(client, users, kind, sheet_name, filename):
    path = f"/api/imports/{kind}"
    assert client.get(path + "/template").status_code == 401
    headers = users[0]["headers"]
    download = client.get(path + "/template", headers=headers)
    assert download.status_code == 200
    assert filename in download.headers["content-disposition"]
    assert download.headers["content-type"].startswith(
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    book = load_workbook(BytesIO(download.content))
    assert book.active.title == sheet_name
    assert "Instrucciones" in book.sheetnames
    instructions = " ".join(str(cell.value or "") for row in book["Instrucciones"] for cell in row)
    assert "lunes" in instructions.lower()
    assert "500" in instructions
    sheet = book[sheet_name]
    # Replace the examples with the user's own plan, retaining the official columns.
    sheet.delete_rows(2, sheet.max_row)
    if kind == "routine":
        sheet.append([3, "Remo personal", 4, 12, 15, 90, "Sin dolor"])
    else:
        sheet.append([3, "Merienda", "Yogur personal", 200, 60, 4, 5, 3, "no"])
    # Excel may reopen on the instructions sheet; importing must still read the data.
    book.active = book.sheetnames.index("Instrucciones")
    output = BytesIO()
    book.save(output)
    book.close()
    files = {"file": (filename, output.getvalue())}
    response = client.post(path + "/preview", headers=headers, files=files)
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["valid"] and result["rows"] == 1
    assert result["days"][0]["day"] == 3
    assert client.get(f"/api/{kind}", headers=headers).json()["items"] == []
    saved = client.post(path + "/confirm", headers=headers, files=files,
                        data={"title": "Mi Excel personal", "week_start": "2026-11-09"})
    assert saved.status_code == 201, saved.text
    record = saved.json()
    assert record["title"] == "Mi Excel personal"
    assert record["active"] is False
    if kind == "diet":
        assert record["daily_totals"][0]["calories"] == 120
    else:
        assert record["days"][0]["exercises"][0]["name"] == "Remo personal"
    assert client.get(f"/api/{kind}", headers=users[1]["headers"]).json()["items"] == []
