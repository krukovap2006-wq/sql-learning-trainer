CREATE TABLE departments(id integer PRIMARY KEY,name text UNIQUE NOT NULL);
CREATE TABLE students(id integer PRIMARY KEY,name text NOT NULL,department_id integer NOT NULL REFERENCES departments(id));
CREATE TABLE courses(id integer PRIMARY KEY,name text UNIQUE NOT NULL,credits integer NOT NULL CHECK(credits>0));
CREATE TABLE enrollments(student_id integer REFERENCES students(id),course_id integer REFERENCES courses(id),grade integer CHECK(grade BETWEEN 2 AND 5),PRIMARY KEY(student_id,course_id));
CREATE INDEX enrollments_course ON enrollments(course_id);
INSERT INTO departments VALUES (1,'ИТ'),(2,'Экономика'),(3,'Математика');
INSERT INTO students VALUES (1,'Анна',1),(2,'Иван',1),(3,'Ольга',2),(4,'Максим',2),(5,'Анна',3),(6,'Лев',3);
INSERT INTO courses VALUES (1,'SQL',3),(2,'Python',4),(3,'Math',3),(4,'Networks',2);
INSERT INTO enrollments VALUES (1,1,5),(2,1,4),(3,1,NULL),(1,2,4),(4,2,5),(4,3,3),(5,3,5),(6,3,NULL);
