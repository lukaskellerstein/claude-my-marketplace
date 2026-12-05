export PATH=/scripts:$PATH BACKUPS=/tmp/b3
# POSIX TZ that makes the local clock read 01:xx now
h=$(date -u +%H); h=${h#0}
export TZ="XXX$((h - 1))"
mkdir -p $BACKUPS
echo "local time: $(date '+%F %H:%M') (TZ=$TZ)"
echo "\$ schedule.sh   (first start, run for 8 s)"
timeout -s INT 8 schedule.sh
today=$(date +%F)
echo "\$ ls $BACKUPS"; ls $BACKUPS
psql_() { PGPASSWORD=school psql -h school-db -U school -d school -tAc "$1"; }
echo "work entered after the 01:xx copy:"; psql_ "create table late(v text)"; psql_ "insert into late values('entered after the early copy')"
echo "\$ schedule.sh --due $today 02"; schedule.sh --due $today 02; echo "[exit $?]  (0 = a copy is due, 1 = not due)"
echo "control, empty of today's folder but with an earlier one:"
mv $BACKUPS/$today $BACKUPS/2000-01-01
echo "\$ schedule.sh --due $today 02"; schedule.sh --due $today 02; echo "[exit $?]"
