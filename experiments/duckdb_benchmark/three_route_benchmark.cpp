#include "duckdb.h"
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

struct SegState { double sum; uint64_t segments; uint64_t boundaries; };
static std::atomic<uint64_t> g_segments{0}, g_boundaries{0};
static idx_t state_size(duckdb_function_info){return sizeof(SegState);} 
static void init(duckdb_function_info,duckdb_aggregate_state state){auto*s=reinterpret_cast<SegState*>(state);s->sum=0;s->segments=0;s->boundaries=0;}
static bool valid(uint64_t*m,idx_t i){return !m||(m[i/64]&(uint64_t(1)<<(i%64)));}
static void update(duckdb_function_info,duckdb_data_chunk input,duckdb_aggregate_state *states){
 idx_t n=duckdb_data_chunk_get_size(input); auto vs=duckdb_data_chunk_get_vector(input,0),ve=duckdb_data_chunk_get_vector(input,1),vv=duckdb_data_chunk_get_vector(input,2),vl=duckdb_data_chunk_get_vector(input,3),vh=duckdb_data_chunk_get_vector(input,4);
 auto*s=reinterpret_cast<int64_t*>(duckdb_vector_get_data(vs));auto*e=reinterpret_cast<int64_t*>(duckdb_vector_get_data(ve));auto*v=reinterpret_cast<double*>(duckdb_vector_get_data(vv));auto*l=reinterpret_cast<int64_t*>(duckdb_vector_get_data(vl));auto*h=reinterpret_cast<int64_t*>(duckdb_vector_get_data(vh));
 auto*ms=duckdb_vector_get_validity(vs),*me=duckdb_vector_get_validity(ve),*mv=duckdb_vector_get_validity(vv),*ml=duckdb_vector_get_validity(vl),*mh=duckdb_vector_get_validity(vh);
 for(idx_t i=0;i<n;i++){if(!valid(ms,i)||!valid(me,i)||!valid(mv,i)||!valid(ml,i)||!valid(mh,i))continue;auto lo=std::max(s[i],l[i]),hi=std::min(e[i],h[i]);if(lo>=hi)continue;auto*st=reinterpret_cast<SegState*>(states[i]);st->sum+=double(hi-lo)*v[i];st->segments++;if(lo!=s[i])st->boundaries++;if(hi!=e[i])st->boundaries++;}
}
static void combine(duckdb_function_info,duckdb_aggregate_state*src,duckdb_aggregate_state*dst,idx_t n){for(idx_t i=0;i<n;i++){auto*s=reinterpret_cast<SegState*>(src[i]);auto*d=reinterpret_cast<SegState*>(dst[i]);d->sum+=s->sum;d->segments+=s->segments;d->boundaries+=s->boundaries;}}
static void finalize(duckdb_function_info,duckdb_aggregate_state*src,duckdb_vector result,idx_t n,idx_t offset){auto*out=reinterpret_cast<double*>(duckdb_vector_get_data(result));for(idx_t i=0;i<n;i++){auto*s=reinterpret_cast<SegState*>(src[i]);out[offset+i]=s->sum;g_segments.fetch_add(s->segments);g_boundaries.fetch_add(s->boundaries);}}
static void q(duckdb_connection c,const std::string&s){duckdb_result r;if(duckdb_query(c,s.c_str(),&r)==DuckDBError){std::string e=duckdb_result_error(&r);duckdb_destroy_result(&r);throw std::runtime_error(e);}duckdb_destroy_result(&r);} 
static int64_t scalar_i64(duckdb_connection c,const std::string&s){duckdb_result r;if(duckdb_query(c,s.c_str(),&r)==DuckDBError)throw std::runtime_error(duckdb_result_error(&r));auto v=duckdb_value_int64(&r,0,0);duckdb_destroy_result(&r);return v;}
static double scalar_double(duckdb_connection c,const std::string&s){duckdb_result r;if(duckdb_query(c,s.c_str(),&r)==DuckDBError)throw std::runtime_error(duckdb_result_error(&r));auto v=duckdb_value_double(&r,0,0);duckdb_destroy_result(&r);return v;}
static std::string pragma_version(duckdb_connection c){duckdb_result r;if(duckdb_query(c,"PRAGMA version",&r)==DuckDBError)throw std::runtime_error(duckdb_result_error(&r));std::ostringstream os;auto cols=duckdb_column_count(&r),rows=duckdb_row_count(&r);for(idx_t i=0;i<rows;i++){for(idx_t j=0;j<cols;j++){char*v=duckdb_value_varchar(&r,j,i);if(j)os<<"|";os<<(v?v:"");duckdb_free(v);}if(i+1<rows)os<<";";}duckdb_destroy_result(&r);return os.str();}
static double timed(duckdb_connection c,const std::string&s){auto a=std::chrono::steady_clock::now();q(c,s);auto b=std::chrono::steady_clock::now();return std::chrono::duration<double,std::milli>(b-a).count();}
static double med(std::vector<double>v){std::sort(v.begin(),v.end());size_t n=v.size();return n%2?v[n/2]:0.5*(v[n/2-1]+v[n/2]);}
static double mean(std::vector<double>v){double s=0;for(auto x:v)s+=x;return s/v.size();}
static std::string explain_text(duckdb_connection c,const std::string&s){duckdb_result r;if(duckdb_query(c,("EXPLAIN "+s).c_str(),&r)==DuckDBError)throw std::runtime_error(duckdb_result_error(&r));std::ostringstream os;idx_t rows=duckdb_row_count(&r),cols=duckdb_column_count(&r);for(idx_t i=0;i<rows;i++){for(idx_t j=0;j<cols;j++){char*v=duckdb_value_varchar(&r,j,i);if(v){os<<v;duckdb_free(v);}os<<"\n";}}duckdb_destroy_result(&r);return os.str();}

int main(int argc,char**argv){
 if(argc<6){std::cerr<<"usage <runs.csv> <summary.csv> <summary.json> <generic_explain.txt> <native_explain.txt>\n";return 2;}
 duckdb_database db=nullptr;duckdb_connection c=nullptr;
 try{
  if(duckdb_open(nullptr,&db)==DuckDBError||duckdb_connect(db,&c)==DuckDBError)throw std::runtime_error("open");
  auto fn=duckdb_create_aggregate_function();duckdb_aggregate_function_set_name(fn,"segment_aggregate_ivm");auto bi=duckdb_create_logical_type(DUCKDB_TYPE_BIGINT),dd=duckdb_create_logical_type(DUCKDB_TYPE_DOUBLE);duckdb_aggregate_function_add_parameter(fn,bi);duckdb_aggregate_function_add_parameter(fn,bi);duckdb_aggregate_function_add_parameter(fn,dd);duckdb_aggregate_function_add_parameter(fn,bi);duckdb_aggregate_function_add_parameter(fn,bi);duckdb_aggregate_function_set_return_type(fn,dd);duckdb_aggregate_function_set_functions(fn,state_size,init,update,combine,finalize);if(duckdb_register_aggregate_function(c,fn)==DuckDBError)throw std::runtime_error("register");duckdb_destroy_aggregate_function(&fn);duckdb_destroy_logical_type(&bi);duckdb_destroy_logical_type(&dd);
  q(c,"PRAGMA threads=1");
  q(c,"CREATE TABLE obs AS SELECT p::BIGINT AS p,t::BIGINT AS t,(((p*17+t*13)%101)-50)::DOUBLE/11.0 AS v FROM range(100) P(p), range(0,101,10) T(t)");
  q(c,"CREATE TABLE segments AS SELECT p,t AS seg_start,lead(t,1,101) OVER(PARTITION BY p ORDER BY t)::BIGINT AS seg_end,v FROM obs");
  const int64_t lo=7,hi=93;
  std::string direct="WITH parts AS (SELECT DISTINCT p FROM obs), buckets AS (SELECT p,b::BIGINT AS b FROM parts,range(7,93) R(b)), filled AS (SELECT p,b,(SELECT v FROM obs o WHERE o.p=buckets.p AND o.t<=buckets.b ORDER BY t DESC LIMIT 1) AS v FROM buckets) SELECT p,sum(v) AS s FROM filled GROUP BY p ORDER BY p";
  std::string generic="SELECT p,sum((least(seg_end,93)-greatest(seg_start,7))*v) AS s FROM segments WHERE seg_end>7 AND seg_start<93 GROUP BY p ORDER BY p";
  std::string native="SELECT p,segment_aggregate_ivm(seg_start,seg_end,v,7,93) AS s FROM segments GROUP BY p ORDER BY p";
  q(c,"CREATE TEMP TABLE direct_out AS "+direct);q(c,"CREATE TEMP TABLE generic_out AS "+generic);g_segments=0;g_boundaries=0;q(c,"CREATE TEMP TABLE native_out AS "+native);
  auto fail_dg=scalar_i64(c,"SELECT count(*) FROM direct_out d FULL OUTER JOIN generic_out g USING(p) WHERE d.p IS NULL OR g.p IS NULL OR abs(d.s-g.s)>1e-12");
  auto fail_dn=scalar_i64(c,"SELECT count(*) FROM direct_out d FULL OUTER JOIN native_out n USING(p) WHERE d.p IS NULL OR n.p IS NULL OR abs(d.s-n.s)>1e-12");
  auto max_dg=scalar_double(c,"SELECT coalesce(max(abs(d.s-g.s)),0) FROM direct_out d JOIN generic_out g USING(p)");
  auto max_dn=scalar_double(c,"SELECT coalesce(max(abs(d.s-n.s)),0) FROM direct_out d JOIN native_out n USING(p)");
  auto gex=explain_text(c,generic), nex=explain_text(c,native);std::ofstream(argv[4])<<gex;std::ofstream(argv[5])<<nex;
  bool native_visible=nex.find("segment_aggregate_ivm")!=std::string::npos;
  // Warm each route three times in balanced rotation before measured timing.
  for(int w=0;w<3;w++){ if(w==0){q(c,direct);q(c,generic);q(c,native);} else if(w==1){q(c,generic);q(c,native);q(c,direct);} else {q(c,native);q(c,direct);q(c,generic);} }
  std::vector<double> td,tg,tn;std::ofstream raw(argv[1]);raw<<"rep,position,route,latency_ms\n";const int reps=33;
  for(int r=0;r<reps;r++){
    const char* order[3]; if(r%3==0){order[0]="direct";order[1]="generic";order[2]="native";} else if(r%3==1){order[0]="generic";order[1]="native";order[2]="direct";} else {order[0]="native";order[1]="direct";order[2]="generic";}
    for(int pos=0;pos<3;pos++){std::string rt=order[pos];double ms=0;if(rt=="direct")ms=timed(c,direct);else if(rt=="generic")ms=timed(c,generic);else ms=timed(c,native);raw<<r<<","<<pos<<","<<rt<<","<<std::setprecision(12)<<ms<<"\n";if(rt=="direct")td.push_back(ms);else if(rt=="generic")tg.push_back(ms);else tn.push_back(ms);}
  }
  g_segments=0;g_boundaries=0;q(c,native);auto segread=g_segments.load(),bound=g_boundaries.load();
  auto obs=scalar_i64(c,"SELECT count(*) FROM obs"),segs=scalar_i64(c,"SELECT count(*) FROM segments");
  auto overlap=scalar_i64(c,"SELECT count(*) FROM segments WHERE seg_end>7 AND seg_start<93");
  double md=med(td),mg=med(tg),mn=med(tn);
  std::string ver=pragma_version(c);
  std::ofstream sf(argv[2]);sf<<"duckdb_version,partitions,observations,segment_rows,generated_bucket_rows,overlapping_segments,boundary_reconstructions,repeats,direct_median_ms,generic_segment_sql_median_ms,native_segment_median_ms,direct_over_generic,direct_over_native,generic_over_native,direct_generic_equality_failures,direct_native_equality_failures,max_abs_diff_direct_generic,max_abs_diff_direct_native,native_explain_visible\n";
  sf<<'"'<<ver<<'"'<<",100,"<<obs<<","<<segs<<",8600,"<<overlap<<","<<bound<<","<<reps<<","<<std::setprecision(12)<<md<<","<<mg<<","<<mn<<","<<md/mg<<","<<md/mn<<","<<mg/mn<<","<<fail_dg<<","<<fail_dn<<","<<max_dg<<","<<max_dn<<","<<(native_visible?1:0)<<"\n";
  std::ofstream js(argv[3]);js<<"{\n  \"duckdb_version\": \""<<ver<<"\",\n  \"threads\": 1,\n  \"partitions\": 100,\n  \"observations\": "<<obs<<",\n  \"segment_rows\": "<<segs<<",\n  \"generated_bucket_rows\": 8600,\n  \"overlapping_segments\": "<<overlap<<",\n  \"boundary_reconstructions\": "<<bound<<",\n  \"repetitions\": "<<reps<<",\n  \"order_schedule\": \"balanced 3-cycle rotation\",\n  \"direct_median_ms\": "<<md<<",\n  \"generic_segment_sql_median_ms\": "<<mg<<",\n  \"native_segment_median_ms\": "<<mn<<",\n  \"direct_over_generic\": "<<md/mg<<",\n  \"direct_over_native\": "<<md/mn<<",\n  \"generic_over_native\": "<<mg/mn<<",\n  \"direct_generic_equality_failures\": "<<fail_dg<<",\n  \"direct_native_equality_failures\": "<<fail_dn<<",\n  \"max_abs_diff_direct_generic\": "<<max_dg<<",\n  \"max_abs_diff_direct_native\": "<<max_dn<<",\n  \"native_explain_visible\": "<<(native_visible?"true":"false")<<"\n}\n";
  std::cout<<"duckdb="<<ver<<" direct="<<md<<" generic="<<mg<<" native="<<mn<<" d/g="<<md/mg<<" d/n="<<md/mn<<" g/n="<<mg/mn<<" eq_dg="<<fail_dg<<" eq_dn="<<fail_dn<<" overlap="<<overlap<<" boundaries="<<bound<<"\n";
  duckdb_disconnect(&c);duckdb_close(&db);return (fail_dg==0&&fail_dn==0&&native_visible&&overlap==1000&&bound==200)?0:5;
 }catch(std::exception&e){std::cerr<<"FAIL "<<e.what()<<"\n";if(c)duckdb_disconnect(&c);if(db)duckdb_close(&db);return 9;}
}
