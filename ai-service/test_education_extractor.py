from education_extractor import extract_education


def test_basic_education():

    sections = {
        "education": [
            "B.Tech Computer Science 2027"
        ]
    }

    result = extract_education(sections)

    assert len(result) == 1
    assert result[0]["degree"].lower().replace(" ", "") in [
        "b.tech",
        "btech"
    ]
    assert result[0]["field_of_study"] == "Computer Science"
    assert result[0]["graduation_year"] == "2027"


def test_missing_information():

    sections = {
        "education": [
            "Bachelor of Science"
        ]
    }

    result = extract_education(sections)

    assert len(result) == 1
    assert result[0]["graduation_year"] is None
    assert result[0]["institution"] is None


def test_multiple_education_records():

    sections = {
        "education": [
            "B.Tech Computer Science 2027",
            "MBA 2029"
        ]
    }

    result = extract_education(sections)

    assert len(result) == 2
    assert result[0]["field_of_study"] == "Computer Science"
    assert result[1]["degree"] == "MBA"


def test_empty_education():

    result = extract_education({})

    assert result == []

def test_multiline_education():

    sections = {
        "education": [
            "Kalinga Institute of Industrial Technology",
            "B.Tech Computer Science",
            "2023 - 2027"
        ]
    }

    result = extract_education(sections)

    assert len(result) == 1

    assert result[0]["institution"] == "Kalinga Institute of Industrial Technology"

    assert result[0]["field_of_study"] == "Computer Science"

    assert result[0]["start_year"] == "2023"

    assert result[0]["end_year"] == "2027"

    assert result[0]["graduation_year"] == "2027"

def test_single_graduation_year():

    sections = {
        "education": [
            "B.Tech Computer Science 2027"
        ]
    }

    result = extract_education(sections)

    assert len(result) == 1
    assert result[0]["start_year"] is None
    assert result[0]["end_year"] == "2027"
    assert result[0]["graduation_year"] == "2027"

if __name__ == "__main__":

    test_basic_education()
    test_missing_information()
    test_multiple_education_records()
    test_empty_education()
    test_multiline_education()

    print("All education extractor tests passed!")