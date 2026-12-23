import duckdb,time
t=time.time()
c=duckdb.connect()
c.execute("INSTALL httpfs;LOAD httpfs;INSTALL spatial;LOAD spatial;SET s3_region='us-west-2';SET threads=12")
c.execute("""COPY (SELECT id, names.primary AS name, height, num_floors, class, subtype, roof_shape, has_parts, sources[1].dataset ds, ST_AsWKB(geometry) g
FROM read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building/*',hive_partitioning=1)
WHERE bbox.xmin>-101.260 AND bbox.xmax<-101.130 AND bbox.ymin>19.655 AND bbox.ymax<19.745) TO 'data/bld.parquet' (FORMAT parquet)""")
print(c.execute("select ds,count(*),count(height),avg(height),count(num_floors) from 'data/bld.parquet' group by 1").fetchall(),time.time()-t)
