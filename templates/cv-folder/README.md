# CV folder

One folder for your CV and the proof behind it: every job, award, screening,
article and talk. Keep it for your whole career. When you need a petition, a renewal, a
grant or a job application, the proof is already there.

The folders follow the order the College Art Association (CAA) recommends for a
CV, and so does the toolkit's CV. Match them by name, not number: the CV skips
sections you have nothing for, so your awards may be section 3 there and
`04_Awards` here.

**Already have a CV folder?** Keep it. Run `o1 setup` on it and the toolkit works
around your own names and order.

**Start here:** copy this folder, rename it (for example `CV`), and file this
year's work first. Then go back one year at a time.

**To add something new:** folders that start with `_YYMMDD` are blanks. Copy the
blank, then fill in the name. A 2027 award becomes `270315_ExampleAwards_Winner`.

| Folder | What goes in it |
|---|---|
| `01_About/A_Photos` | Headshots, portraits and photos of you working. Keep the photographer's name for credits. |
| `01_About/B_Bio_and_Press_Kit` | Short and long bios, logos, and the press kit you send out. |
| `02_Education/_YYMMDD_School_Degree` | Blank to copy, one per school: diploma, transcript, scholarships. |
| `03_Professional_Experience/A_Work/_YYMMDD_Organization_Role/01_Contract` | Offer letter or contract, with your title and dates. |
| `03_Professional_Experience/A_Work/_YYMMDD_Organization_Role/02_Pay_Records` | Pay records or invoices. Private: share only if your attorney asks. |
| `03_Professional_Experience/A_Work/_YYMMDD_Organization_Role/03_Proof_of_Role` | Verification letters, credits and anything that shows what you were responsible for. |
| `03_Professional_Experience/B_Teaching/_YYMMDD_School_Course` | Blank to copy, one per course or post: contract, syllabus, course listing. |
| `04_Awards/_YYMMDD_Organization_Award/01_Proof` | Certificate, the winners page saved as a PDF, and the announcement. |
| `04_Awards/_YYMMDD_Organization_Award/02_Entry` | What you entered, the credits you listed, and the entry receipt. |
| `04_Awards/_YYMMDD_Organization_Award/03_About_the_Award` | Judges, number of entries, countries, past winners. This shows how much the award means. |
| `05_Exhibition_Record/_YYMMDD_Work_Event_City/01_Proof` | Selection letter, program, event page saved as a PDF, and the credit on screen. |
| `05_Exhibition_Record/_YYMMDD_Work_Event_City/02_Work` | The finished piece. |
| `05_Exhibition_Record/_YYMMDD_Work_Event_City/03_Stills` | Still frames, and photos of the work on show. |
| `06_Commissions/_YYMMDD_Client_Project/01_Contract` | Client work, one folder per project: the brief, contract or statement of work. |
| `06_Commissions/_YYMMDD_Client_Project/02_Work` | The finished piece and stills. |
| `06_Commissions/_YYMMDD_Client_Project/03_Proof_and_Results` | Credits, the client's page, case studies and results. If nothing names you, add a letter that confirms your role. |
| `07_Bibliography/_YYMMDD_Publication_Title` | Blank to copy, one per article, review or interview about you or your work. Save the page as a PDF, because links die. |
| `08_Publications_as_Author` | Articles, books and tutorials you wrote. |
| `09_Lectures_and_Workshops/_YYMMDD_Type_Organization_Topic/01_Invitation` | The invitation or agreement, showing that they asked you. |
| `09_Lectures_and_Workshops/_YYMMDD_Type_Organization_Topic/02_Promotion` | Event page saved as a PDF, posters and posts that name you. |
| `09_Lectures_and_Workshops/_YYMMDD_Type_Organization_Topic/03_Slides` | Your slides or handouts. |
| `09_Lectures_and_Workshops/_YYMMDD_Type_Organization_Topic/04_Photos` | Photos or a recording of you speaking. |
| `10_Collections` | Museums, archives or companies that hold your work, and proof of each. |
| `11_Other` | Judging, residencies, memberships, service, certificates and languages. Judging can support an O-1 case, so keep the invitation. |
| `12_Client_List` | Your client list, and proof of who each job was for. |
| `13_References` | Letters about you, and contact details for people who would write one. |
| `99_O1_Visa` | Your petition and renewal folders go here. |
| `_CV_and_Resume` | Your master CV, and the shorter versions you send out. Put old ones in a folder named `_old`. |

## The toolkit's files

These sit next to your sections. Claude fills them in for you.

| File or folder | What it is |
|---|---|
| `profile.yaml` | Your details, education, jobs and talks. Your CV is built from this and `projects/`. |
| `projects/` | One file per work, listing its awards, press and other evidence. |
| `evidence/` | New screenshots land here, and you can drop other new files here too. Once you have checked one, move it into its section, such as `04_Awards/.../01_Proof`. |
| `out/` | Everything the toolkit makes: CV, evidence list, letters, portfolio. It appears the first time you run something. |

- **You can move screenshots and stills, but don't rename them.** The toolkit finds them by
  file name anywhere in this folder, except in `out/` and `99_O1_Visa`.
- **Don't keep anything of your own in `out/`.** Files there get replaced. Copy
  the versions you send out into `_CV_and_Resume` or your petition folder.

## Keeping it tidy

- **Start names with the date:** `YYMMDD`. Use `XX` for a part you don't know,
  such as `2305XX`. Don't guess a date.
- **Save the page, not only the link.** Websites change and disappear.
- **Keep the numbered folders**, even the empty ones, so the order stays the same
  as your career grows.
- **File letters about you in `13_References`.** Letters you write for other
  people are their records, so keep them somewhere else.
- **Keep it private.** It can hold contracts, pay records and transcripts. Share
  single files, not the whole folder.
