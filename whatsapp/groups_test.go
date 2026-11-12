package whatsapp

import "testing"

func TestParsePhoneOrJID(t *testing.T) {
	ok := map[string]string{
		"+49 151 65722954":             "4915165722954@s.whatsapp.net",
		"0049151 65722954":             "4915165722954@s.whatsapp.net",
		"4915165722954@s.whatsapp.net": "4915165722954@s.whatsapp.net",
		"+1 (786) 543-0131":            "17865430131@s.whatsapp.net",
	}
	for in, want := range ok {
		j, err := ParsePhoneOrJID(in)
		if err != nil || j.String() != want {
			t.Errorf("%q -> %v, %v; want %s", in, j, err, want)
		}
	}
	for _, bad := range []string{"0151 65722954", "+49 12"} {
		if _, err := ParsePhoneOrJID(bad); err == nil {
			t.Errorf("%q should fail", bad)
		}
	}
}
