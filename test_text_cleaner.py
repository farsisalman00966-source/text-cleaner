import unittest

from text_cleaner_main import clean_names


class CleanNamesTest(unittest.TestCase):
    def check(self, raw, expected):
        self.assertEqual(clean_names(raw), expected)

    def test_one_name_per_line(self):
        self.check("John Smith\nMary Jones\r\nAli Khan", ["John Smith", "Mary Jones", "Ali Khan"])
        self.check("John Smith,\n\nMary Jones", ["John Smith", "Mary Jones"])

    def test_list_markers(self):
        self.check("1. John Smith\n2) Mary Jones\n(3) Ali Khan\n10.Sara\n- Omar",
                   ["John Smith", "Mary Jones", "Ali Khan", "Sara", "Omar"])

    def test_scripts_are_kept(self):
        for name in ("राहुल", "محمّد", "مُحَمَّد", "क्\u200dष", "علی\u200cرضا", "José", "Jose\u0301"):
            self.check(name, [name])
        self.check("علی، سارہ", ["علی", "سارہ"])
        self.check("१. राहुल\n۲. علی", ["राहुल", "علی"])

    def test_emoji_leave_nothing_behind(self):
        self.check("❤️ John\n👨\u200d👩\u200d👧\nMary❤️, 1️⃣ Ali", ["John", "Mary", "Ali"])

    def test_existing_behaviour(self):
        self.check("John Smith (25), Mary   O'Brien!!, , @Dr. Jean-Luc_99, Sam Jr.",
                   ["John Smith", "Mary O'Brien", "Dr. Jean-Luc", "Sam Jr."])
        self.check("Ann, Ann", ["Ann", "Ann"])
        self.check("123, - , .", [])

    def test_commas_are_added(self):
        two = ["John Smith", "Mary Jones"]
        for raw in ("John Smith; Mary Jones", "John Smith | Mary Jones", "John Smith & Mary Jones",
                    "John Smith and Mary Jones", "John Smith, and Mary Jones", "John Smith / Mary Jones",
                    "1. John Smith 2. Mary Jones", "1) John Smith 2) Mary Jones", "John Smith (25) Mary Jones",
                    "John Smith1 Mary Jones2", "John Smith1Mary Jones2", "John Smith - Mary Jones",
                    "John Smith – Mary Jones", "John Smith. Mary Jones.", "John SmithMary Jones",
                    "• John Smith • Mary Jones", "a) John Smith b) Mary Jones", "John Smith* Mary Jones",
                    "John Smith 0300-1234567 Mary Jones"):
            with self.subTest(raw):
                self.check(raw, two)
        self.check("Dr. Ali Khan Dr. Sara Khan Prof. Dr. Omar", ["Dr. Ali Khan", "Dr. Sara Khan", "Prof. Dr. Omar"])

    def test_journal_author_list(self):
        raw = (
            "T. D. Trinh,a,b S. C. J. Jorgensen,a E. J. Zasowski,a,c K. C. Claeys,a,d "
            "A. M. Lagnf,a S. J. Estrada,e,f D. J. Delaportes,g\n"
            "K.P. Klinker,i* K. S. Kaye,a,j S. L. Davis,a,k M. J. Rybaka,l,m"
        )
        expected = [
            "T. D. Trinh", "S. C. J. Jorgensen", "E. J. Zasowski", "K. C. Claeys", "A. M. Lagnf",
            "S. J. Estrada", "D. J. Delaportes", "K.P. Klinker", "K. S. Kaye", "S. L. Davis",
            # The marker "a" is stuck to this surname, and nothing tells it from a real "Rybaka".
            "M. J. Rybaka",
        ]
        self.check(raw, expected)
        # The same list without its commas.
        self.check(raw.replace(",", " "), expected)
        self.check(" ".join(expected), expected)

    def test_middle_dots(self):
        expected = ["Jennifer Hammond", "Michael Benigno", "Nataly Bleibdrey", "Wajeeha Ansari"]
        self.check("Jennifer Hammond1 · Michael Benigno2 · Nataly Bleibdrey2 · Wajeeha Ansari2 ", expected)
        self.check(" · ".join(expected), expected)

    def test_markers_on_their_own_lines(self):
        self.check(
            "Masatoshi Kudo \na    Richard S. Finn \nb    Peter R. Galle \nc    Andrew X. Zhu \nd, e    \n"
            "Michel Ducreux \nf    Ann-Lii Cheng \ng    Masafumi Ikeda \nh    Kaoru Tsuchiya \ni     \n"
            "Ken-ichi Aoki \nj    Jing Jia \nk    Riccardo Lencioni \nl",
            ["Masatoshi Kudo", "Richard S. Finn", "Peter R. Galle", "Andrew X. Zhu", "Michel Ducreux",
             "Ann-Lii Cheng", "Masafumi Ikeda", "Kaoru Tsuchiya", "Ken-ichi Aoki", "Jing Jia",
             "Riccardo Lencioni"],
        )

    def test_numbered_authors_over_several_lines(self):
        self.check(
            "Yosuke Kito1,\n, Hisato Kawakami*,2,\n, Seiichiro Mitani2, Shinichi Nishina3, \n"
            "Takao Tsuzuki5, Takashi Ohta8, \nHiroo Katsuya9, Shuichi Hironaka15, Kei Muro\n"
            "Krishnansu S. Tewari, M.D., Michael W. Sill, Ph.D.",
            ["Yosuke Kito", "Hisato Kawakami", "Seiichiro Mitani", "Shinichi Nishina", "Takao Tsuzuki",
             "Takashi Ohta", "Hiroo Katsuya", "Shuichi Hironaka", "Kei Muro", "Krishnansu S. Tewari, M.D.",
             "Michael W. Sill, Ph.D."],
        )

    def test_degrees_and_wrapped_names(self):
        self.check(
            "Krishnansu S. Tewari, M.D., Michael W. Sill, Ph.D., Harry J. Long III, M.D., Richard T.\n"
            "Penson, M.D., Helen Huang, M.S., Lois M. Ramondetta, M.D., Lisa M. Landrum, M.D., Ana\n"
            "Oaknin, M.D., Thomas J. Reid, M.D., Helen E. Michael, M.D., and\nBradley J. Monk, M.D\n"
            "Carol Aghajanian, Jing Yi, and Lawrence R. Nycum",
            ["Krishnansu S. Tewari, M.D.", "Michael W. Sill, Ph.D.", "Harry J. Long III, M.D.",
             "Richard T. Penson, M.D.", "Helen Huang, M.S.", "Lois M. Ramondetta, M.D.",
             "Lisa M. Landrum, M.D.", "Ana Oaknin, M.D.", "Thomas J. Reid, M.D.", "Helen E. Michael, M.D.",
             "Bradley J. Monk, M.D", "Carol Aghajanian", "Jing Yi", "Lawrence R. Nycum"],
        )
        self.check("John Smith MD PhD, Mary Jones, MD, PhD", ["John Smith MD PhD", "Mary Jones, MD, PhD"])
        self.check("Khan MA, Smith MD", ["Khan MA", "Smith MD"])
        self.check("Smith, M.D., Jones, K.", ["Smith, M.D.", "Jones, K."])
        self.check("Md Rahman, Md. Karim", ["Md Rahman", "Md. Karim"])

    def test_line_breaks_that_separate_names(self):
        self.check("Ali\nSara\nOmar", ["Ali", "Sara", "Omar"])
        self.check("Ali Khan, Sara Khan\nOmar Khan, Zaid Khan", ["Ali Khan", "Sara Khan", "Omar Khan", "Zaid Khan"])
        self.check("Kumar A., Smith J.\nJones M., Lee K.", ["Kumar A.", "Smith J.", "Jones M.", "Lee K."])
        self.check("Ali Khan, Richard T.\n\nSara Khan", ["Ali Khan", "Richard T.", "Sara Khan"])

    def test_surname_first(self):
        self.check("Smith, John; Jones, Mary; Khan, Ali", ["Smith, John", "Jones, Mary", "Khan, Ali"])
        self.check("Smith, John1; Jones, Mary B.2", ["Smith, John", "Jones, Mary B."])
        self.check("Smith, John\nJones, Mary", ["Smith, John", "Jones, Mary"])
        self.check("Smith, J. A., Jones, M., & van der Berg, A.", ["Smith, J. A.", "Jones, M.", "van der Berg, A."])
        self.check("Smith, JA, Jones, M", ["Smith, JA", "Jones, M"])
        self.check("Smith JA Jones M Khan A", ["Smith JA", "Jones M", "Khan A"])
        self.check("Ali Khan, Sara Khan; Omar Khan, Zaid Khan", ["Ali Khan", "Sara Khan", "Omar Khan", "Zaid Khan"])

    def test_degrees_after_any_name(self):
        for raw in ("J. Smith, M.D.; Sukarno, MD; Smith J, PhD", "J. Smith, M.D., Sukarno, MD, Smith J, PhD"):
            self.check(raw, ["J. Smith, M.D.", "Sukarno, MD", "Smith J, PhD"])
        self.check("John Smith, FACC, Mary Jones, M.B.B.S., Ali Khan, XYZP",
                   ["John Smith, FACC", "Mary Jones, M.B.B.S.", "Ali Khan, XYZP"])
        self.check("John Smith MD Mary Jones PhD", ["John Smith MD", "Mary Jones PhD"])

    def test_gaps_separate_names(self):
        two = ["John Smith", "Mary Jones"]
        for raw in ("John Smith\tMary Jones", "John Smith    Mary Jones", "John Smith + Mary Jones",
                    "John Smith with Mary Jones", "John Smith a Mary Jones b"):
            with self.subTest(raw):
                self.check(raw, two)
        self.check("John A. Smith Mary B. Jones", ["John A. Smith", "Mary B. Jones"])
        self.check("Mary   O'Brien", ["Mary O'Brien"])

    def test_other_text_is_removed(self):
        two = ["John Smith", "Mary Jones"]
        for raw in ("John Smith (john.smith@mail.com), Mary Jones", "John Smith, Mary Jones, et al.",
                    "John Smith https://orcid.org/0000-0002-1825-0097, Mary Jones", "Authors: John Smith, Mary Jones",
                    "John Smith, Mary Jones, for the ABC Study Group",
                    "John Smith and Mary Jones, on behalf of the KEYNOTE Investigators",
                    "John Smith<sup>a</sup>, Mary Jones<sup>2</sup>", "'John Smith', 'Mary Jones'",
                    "John Smith1, Mary Jones2\n1Department of Medicine, Harvard University, Boston\n2School of Law, Oxford"):
            with self.subTest(raw):
                self.check(raw, two)
        self.check("Rose Group, Sara College, Forrest Center", ["Rose Group", "Sara College", "Forrest Center"])

    def test_full_name_split_by_a_full_line(self):
        self.check(
            "Mary Jones, Ali Khan, Sara Bibi, Omar Farooq, Usman Ghani, Juan Carlos\n"
            "Garcia Lopez, Zara Noor, Bilal Ahmed, Hina Shah, Adeel Raza, Jean-\nLuc Picard",
            ["Mary Jones", "Ali Khan", "Sara Bibi", "Omar Farooq", "Usman Ghani", "Juan Carlos Garcia Lopez",
             "Zara Noor", "Bilal Ahmed", "Hina Shah", "Adeel Raza", "Jean-Luc Picard"],
        )

    def test_junk_does_not_delete_names(self):
        for raw in ("Mary Jones@68?", "<Mary> Jones", "Ma@ry Jon@es", "@Mary @Jones", "Mary J<o>nes", "<Mary Jones>",
                    "Mary Jones (mary.jones2@mail.co.uk)", "<b>Mary</b> <a href='x'>Jones</a>", "Mary Jones <mary@mail.com>"):
            with self.subTest(raw):
                self.check(raw, ["Mary Jones"])
        self.check("Al9i Brow9n, Sara Khan1a", ["Ali Brown", "Sara Khan"])
        self.check("John Smi7th, <Li Wei>, Peter@ Khan", ["John Smith", "Li Wei", "Peter Khan"])

    def test_commas_are_not_added_inside_names(self):
        for name in ("Ronald McDonald Jr.", "John J. Smith", "J. R. R. Tolkien", "Mohd. Ali Khan", "Syed Mohd. Ali",
                     "Syed AbdulRahman Khan", "Jean-Luc Picard", "Mary-Ann O'Brien", "Andy Anderson", "Sandy Rand",
                     "Muhammad Ali Khan", "Ludwig van Beethoven", "Prof. Dr. Omar", "LeBron James", "李 小龙", "李"):
            with self.subTest(name):
                self.check(name, [name])
        self.check("John Smith, Jr., Ali Khan, III", ["John Smith Jr.", "Ali Khan III"])
        self.check("J0hn Smith", ["Jhn Smith"])

    def test_stray_letters_are_removed(self):
        two = ["John Smith", "Mary Jones"]
        for raw in ("John Smith a, Mary Jones b", "a John Smith, b Mary Jones", "John x Smith, Mary Jones",
                    "John Smith, a, Mary Jones, B", "John Smith a,b,*, Mary Jones c", "John Smith1,a, Mary Jones2,b",
                    "John Smith1a, Mary Jones 2b", "John Smithᵃ, Mary Jonesᵇ²", "a. John Smith\nb. Mary Jones",
                    "John Smith (a), Mary Jones (b)"):
            with self.subTest(raw):
                self.check(raw, two)

    def test_initials_and_particles_are_kept(self):
        for name in ("John J Smith", "Smith J", "J Smith", "José Ortega y Gasset", "Gerard 't Hooft",
                     "john j smith", "j. smith", "Mª José García"):
            with self.subTest(name):
                self.check(name, [name])
        self.check("Smith, J., & Jones, M.", ["Smith, J.", "Jones, M."])


if __name__ == "__main__":
    unittest.main()
