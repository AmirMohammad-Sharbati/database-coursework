-- These are for rechecking:
DROP TABLE IF EXISTS 
	organization,
	term,
	student,
	candidate,
	student_vote_candidate,
	org_member,
	member_withdrawal,
	secretary
	CASCADE;


CREATE TABLE organization (
	name 			TEXT		PRIMARY KEY,
	founded_year	SMALLINT 	NOT NULL,
	charter 		TEXT 		NOT NULL,
	members_count 	INT 		NOT NULL
);

CREATE TABLE term (
	org_name 		TEXT 		NOT NULL REFERENCES organization(name) ON DELETE CASCADE, 
	-- By deleting the organization, the term will also be deleted.
	term_number		SMALLINT 	NOT NULL,
	election_date	DATE 		NOT NULL,
	PRIMARY KEY (org_name, term_number)
);

CREATE TABLE student (
	student_id	INT 	PRIMARY KEY,
	firstname	TEXT	NOT NULL,
	lastname	TEXT	NOT NULL
);

CREATE TABLE candidate (
	org_name	TEXT		NOT NULL,
	term_number	SMALLINT	NOT NULL,
	student_id	INT 		REFERENCES student(student_id) ON DELETE CASCADE,
	candid_id	INT,
	status		VARCHAR(20) NOT NULL, 
		CHECK (status IN ('nominated','qualified','disqualified','withdrawn')),
	votes_count	SMALLINT	NOT NULL DEFAULT 0,

	PRIMARY KEY (org_name, term_number, student_id),
	FOREIGN KEY (org_name, term_number) 
		REFERENCES term (org_name, term_number) ON DELETE CASCADE
);

CREATE TABLE student_vote_candidate (
	voter_stud_id		INT		 NOT NULL REFERENCES student(student_id) ON DELETE CASCADE,
	organization_name	TEXT	 NOT NULL,
	term_number			SMALLINT NOT NULL,
	candid_stud_id		INT		 NOT NULL,
	FOREIGN KEY (organization_name, term_number, candid_stud_id) 
		REFERENCES candidate (org_name, term_number, student_id) ON DELETE CASCADE,
	PRIMARY KEY (voter_stud_id, organization_name, term_number, candid_stud_id)
);

CREATE TABLE org_member (
	organization_name	TEXT 	 	NOT NULL,
	term_number			SMALLINT 	NOT NULL,
	member_stud_id		INT	 		NOT NULL,
	membership_type		VARCHAR(10)	NOT NULL
		CHECK (membership_type IN ('main', 'alternate')),
	membership_period	DATERANGE, -- something like this: '[2024-01-01,2024-12-31]',
	
	FOREIGN KEY (organization_name, term_number, member_stud_id) 
		REFERENCES candidate (org_name, term_number, student_id) ON DELETE CASCADE,
	PRIMARY KEY (organization_name, term_number, member_stud_id)
);

-- We can add withdrawal column to organization_member table instead of having additional table
CREATE TABLE member_withdrawal(
	organization_name	TEXT		NOT NULL,
	term_number			SMALLINT	NOT NULL,
	member_stud_id		INT			NOT NULL,
	alternate_stud_id	INT			NOT NULL,
	date_of_change		DATE,

	PRIMARY KEY (organization_name, term_number, member_stud_id),
	
	FOREIGN KEY (organization_name, term_number, member_stud_id) 
		REFERENCES org_member (organization_name, term_number, member_stud_id) ON DELETE CASCADE,
	FOREIGN KEY (organization_name, term_number, alternate_stud_id) 
		REFERENCES org_member (organization_name, term_number, member_stud_id) ON DELETE CASCADE
);

CREATE TABLE secretary (
	org_name		TEXT		NOT NULL,
	term_number		SMALLINT	NOT NULL,
	member_stud_id	INT			NOT NULL,
	role			VARCHAR(20) CHECK (role IN ('secretary', 'vice_secretary')),
	
	FOREIGN KEY (org_name, term_number, member_stud_id) 
		REFERENCES org_member (organization_name, term_number, member_stud_id) ON DELETE CASCADE,
	PRIMARY KEY (org_name, term_number, role)
);

